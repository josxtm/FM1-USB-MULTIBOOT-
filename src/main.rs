use anyhow::{Context, Result};
use fm1_flow_lab::*;
use std::time::Instant;
fn main() -> Result<()> {
    let path = std::env::args_os()
        .nth(1)
        .context("Usage: fm1-flow-lab file.fmx.json")?;
    let bytes = read(path.as_ref())?;
    let export = PluginExport::parse(&bytes)?;
    PluginExport::validate_editor(&bytes)?;
    export.validate_audio()?;
    println!("{:?} ABI=1 rate=48000 frames=128", export.name());
    for p in export.host()?.parameters() {
        println!("{p:?}");
    }
    for n in [1, 4, 8, 16] {
        let mut h = export.host()?;
        let (mut l, mut r) = ([0.; 128], [0.; 128]);
        for i in 0..n {
            h.on(48 + i, 100)?;
        }
        for _ in 0..32 {
            h.render(&mut l, &mut r)?;
        }
        let mut times = [0u128; 1000];
        let mut peak = 0f32;
        for t in &mut times {
            let start = Instant::now();
            h.render(&mut l, &mut r)?;
            *t = start.elapsed().as_nanos();
            for x in l.iter().chain(&r) {
                peak = peak.max(x.abs());
            }
        }
        for i in 0..n {
            h.off(48 + i)?;
        }
        h.render(&mut l, &mut r)?;
        times.sort_unstable();
        println!(
            "notes={n} peak={peak} after_off_first_L={} p50_ns={} p99_ns={} max_ns={} over_budget={}",
            l[0],
            times[499],
            times[989],
            times[999],
            times.iter().filter(|&&t| t > 2666666).count()
        );
    }
    Ok(())
}
