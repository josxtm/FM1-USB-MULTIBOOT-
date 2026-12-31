use anyhow::{Context, Result, ensure};
use base64::{Engine as _, engine::general_purpose::STANDARD};
use flate2::read::MultiGzDecoder;
use serde::Deserialize;
const MAX_EXPORT_BYTES: usize = 4 * 1024 * 1024;
const MAX_DSP_BYTES: usize = 1024 * 1024;
const MAX_EDITOR_BYTES: usize = 8 * 1024 * 1024;
const MAX_PARAMS: usize = 256;

#[derive(Deserialize)]
struct Export {
    name: String,
    #[serde(rename = "type")]
    kind: String,
    wasm: String,
    metadata: String,
    html: String,
}

#[derive(Clone, Copy, PartialEq, Eq)]
enum PluginKind {
    Instrument,
    Effect,
}

#[derive(Deserialize)]
struct Metadata {
    params: Vec<Parameter>,
}

#[derive(Deserialize, Clone, Debug)]
pub struct Parameter {
    pub id: usize,
    pub name: String,
    pub min: f32,
    pub max: f32,
    pub default: f32,
    #[serde(default)]
    pub label: String,
    #[serde(default)]
    pub stepped: bool,
    #[serde(default)]
    pub choices: Vec<String>,
    #[serde(default = "automatable")]
    pub automatable: bool,
}

fn automatable() -> bool {
    true
}

pub struct PluginExport {
    name: String,
    kind: PluginKind,
    params: Vec<Parameter>,
    wasm: Vec<u8>,
}

impl PluginExport {
    pub fn parse(bytes: &[u8]) -> Result<Self> {
        let export = Self::read_export(bytes)?;
        let kind = match export.kind.as_str() {
            "vst_instrument" => PluginKind::Instrument,
            "vst_effect" => PluginKind::Effect,
            _ => anyhow::bail!("This FMX file must contain a Flow Music instrument or effect"),
        };
        let Metadata { params } =
            serde_json::from_str(&export.metadata).context("Invalid FMX parameter metadata")?;
        ensure!(params.len() <= MAX_PARAMS, "Too many FMX parameters");
        for (index, p) in params.iter().enumerate() {
            ensure!(
                p.id == index
                    && !p.name.trim().is_empty()
                    && !p.name.contains('\0')
                    && p.min.is_finite()
                    && p.max.is_finite()
                    && (p.min..=p.max).contains(&p.default)
                    && (!p.stepped || [p.min, p.max, p.default].iter().all(|v| v.fract() == 0.0)),
                "Invalid FMX definition for parameter {index}"
            );
        }
        Ok(Self {
            name: export.name,
            kind,
            params,
            wasm: decompress(&export.wasm, MAX_DSP_BYTES).context("Invalid FMX DSP payload")?,
        })
    }

    fn read_export(bytes: &[u8]) -> Result<Export> {
        ensure!(bytes.len() <= MAX_EXPORT_BYTES, "FMX file is too large");
        let export: Export =
            serde_json::from_slice(bytes).context("Invalid Flow Music FMX file")?;
        ensure!(
            !export.name.trim().is_empty() && !export.name.chars().any(char::is_control),
            "Invalid FMX plugin name"
        );
        Ok(export)
    }

    pub fn validate_audio(&self) -> Result<()> {
        let mut dsp = dsp::Dsp::new(&self.wasm, self.kind, self.params.len(), 48_000.0)
            .context("Unsupported Flow Music DSP")?;
        let params: Vec<_> = self.params.iter().map(|p| p.default).collect();
        let mut left = [0.0; 128];
        let mut right = [0.0; 128];
        if self.kind == PluginKind::Effect {
            let signal = std::array::from_fn::<_, 128, _>(|i| 0.25 * (i as f32 * 0.11).sin());
            dsp.render(&params, Some([&signal, &signal]), &mut left, &mut right)?;
        } else {
            dsp.render(&params, None, &mut left, &mut right)?;
            dsp.note_on(60, 100)?;
            dsp.render(&params, None, &mut left, &mut right)?;
            dsp.note_off(60)?;
        }
        Ok(())
    }

    pub fn validate_editor(bytes: &[u8]) -> Result<()> {
        let html = decompress(&Self::read_export(bytes)?.html, MAX_EDITOR_BYTES)
            .context("Invalid FMX editor")?;
        let html = std::str::from_utf8(&html).context("FMX editor must be UTF-8 HTML")?;
        ensure!(!html.trim().is_empty(), "The FMX editor is empty");
        Ok(())
    }
}

fn decompress(encoded: &str, limit: usize) -> Result<Vec<u8>> {
    let compressed = STANDARD.decode(encoded)?;
    let mut bytes = Vec::new();
    MultiGzDecoder::new(compressed.as_slice())
        .take(limit as u64 + 1)
        .read_to_end(&mut bytes)?;
    ensure!(bytes.len() <= limit, "FMX payload is too large");
    Ok(bytes)
}

pub fn read(path: &Path) -> Result<Vec<u8>> {
    ensure!(path.metadata()?.is_file(), "Select an FMX file");
    let file = File::open(path)?;
    let mut bytes = Vec::new();
    file.take(MAX_EXPORT_BYTES as u64 + 1)
        .read_to_end(&mut bytes)?;
    ensure!(bytes.len() <= MAX_EXPORT_BYTES, "FMX file is too large");
    Ok(bytes)
}
use std::{fs::File, io::Read, path::Path};
mod dsp;

pub struct Host {
    dsp: dsp::Dsp,
    params: Vec<Parameter>,
    values: Vec<f32>,
}
impl PluginExport {
    pub fn name(&self) -> &str {
        &self.name
    }
    pub fn host(&self) -> Result<Host> {
        ensure!(self.kind == PluginKind::Instrument, "Instrument required");
        Ok(Host {
            dsp: dsp::Dsp::new(&self.wasm, self.kind, self.params.len(), 48000.)?,
            params: self.params.clone(),
            values: self.params.iter().map(|p| p.default).collect(),
        })
    }
}
impl Host {
    pub fn parameters(&self) -> &[Parameter] {
        &self.params
    }
    pub fn set(&mut self, id: usize, value: f32) -> Result<()> {
        let p = self.params.get(id).context("Unknown parameter")?;
        ensure!(
            (p.min..=p.max).contains(&value) && (!p.stepped || value.fract() == 0.),
            "Invalid value"
        );
        self.values[id] = value;
        Ok(())
    }
    pub fn on(&mut self, k: u8, v: u8) -> Result<()> {
        ensure!(k < 128 && v > 0 && v < 128, "Invalid MIDI");
        Ok(self.dsp.note_on(k, v)?)
    }
    pub fn off(&mut self, k: u8) -> Result<()> {
        ensure!(k < 128, "Invalid MIDI");
        Ok(self.dsp.note_off(k)?)
    }
    pub fn reset(&mut self) -> Result<bool> {
        Ok(self.dsp.reset()?)
    }
    pub fn render(&mut self, l: &mut [f32], r: &mut [f32]) -> Result<()> {
        l.fill(0.);
        r.fill(0.);
        ensure!(
            (1..=dsp::MAX_BLOCK).contains(&l.len()) && l.len() == r.len(),
            "Invalid block"
        );
        Ok(self.dsp.render(&self.values, None, l, r)?)
    }
}

impl Host {
    /// Stereo F32, LRLR. On success every returned frame is valid.
    pub fn render_interleaved(&mut self, out: &mut [f32]) -> Result<usize> {
        out.fill(0.);
        let frames = out.len() / 2;
        ensure!(
            out.len() % 2 == 0 && (1..=dsp::MAX_BLOCK).contains(&frames),
            "Invalid stereo buffer"
        );
        let (mut l, mut r) = ([0.; dsp::MAX_BLOCK], [0.; dsp::MAX_BLOCK]);
        self.render(&mut l[..frames], &mut r[..frames])?;
        for (i, pair) in out.chunks_exact_mut(2).enumerate() {
            pair.copy_from_slice(&[l[i], r[i]]);
        }
        Ok(frames)
    }
}

mod bridge;
