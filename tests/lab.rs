use base64::{Engine, engine::general_purpose::STANDARD};
use flate2::{Compression, write::GzEncoder};
use fm1_flow_lab::*;
use serde_json::json;
use std::io::Write;
const PROBE: &str = include_str!("probe.wat");
fn pack(b: &[u8]) -> String {
    let mut z = GzEncoder::new(vec![], Compression::fast());
    z.write_all(b).unwrap();
    STANDARD.encode(z.finish().unwrap())
}
fn fixture(s: &str) -> Vec<u8> {
    json!({"name":"Synthetic DC probe","type":"vst_instrument","html":pack(b"<p>probe</p>"),"wasm":pack(&wat::parse_str(s).unwrap()),"metadata":json!({"params":[{"name":"gain","id":0,"min":0,"max":1,"default":0.0625}]}).to_string()}).to_string().into_bytes()
}
fn host(s: &str) -> anyhow::Result<Host> {
    PluginExport::parse(&fixture(s))?.host()
}
fn check(h: &mut Host, v: f32) {
    let (mut l, mut r) = ([9.; 128], [9.; 128]);
    h.render(&mut l, &mut r).unwrap();
    assert_eq!(l, [v; 128]);
    assert_eq!(l, r)
}
#[test]
fn voices_and_isolation() {
    let b = fixture(PROBE);
    PluginExport::validate_editor(&b).unwrap();
    let mut a = host(PROBE).unwrap();
    let mut other = host(PROBE).unwrap();
    for i in 0..16 {
        a.on(48 + i, 100).unwrap();
        check(&mut a, (i + 1) as f32 / 16.);
    }
    check(&mut other, 0.);
    a.set(0, 0.03125).unwrap();
    check(&mut a, 0.5);
    for i in 0..16 {
        a.off(48 + i).unwrap();
        check(&mut a, (15 - i) as f32 / 32.);
    }
    assert!(a.set(0, f32::NAN).is_err());
    assert!(a.set(0, 2.).is_err());
    assert!(a.set(1, 0.).is_err());
    assert!(a.render(&mut [0.; 1025], &mut [0.; 1025]).is_err());
}
#[test]
fn rejects() {
    for s in [
        PROBE.replacen("const 1)", "const 2)", 1),
        PROBE.replace("getNumParams", "missing"),
        PROBE.replace("(module", "(module (import \"env\" \"network\" (func))"),
        PROBE.replace("\"memory\") 2", "\"memory\") 257"),
        PROBE.replace("noteOff", "missing"),
        PROBE.replace(
            "getNumParams\") (result i32) i32.const 1",
            "getNumParams\") (result i32) i32.const 2",
        ),
    ] {
        assert!(host(&s).is_err());
    }
    assert!(PluginExport::parse(&vec![0; 4194305]).is_err());
}
#[test]
fn fuel() {
    let mut a = host(&PROBE.replace("(loop $fill", "(loop br 0) (loop $fill")).unwrap();
    let mut l = [1.];
    assert!(
        a.render(&mut l, &mut [1.])
            .unwrap_err()
            .to_string()
            .contains("fuel")
    );
    assert_eq!(l, [0.]);
}
#[test]
fn sanitize() {
    check(
        &mut host(&PROBE.replace("local.get $v", "f32.const nan")).unwrap(),
        0.,
    )
}
#[test]
fn cli() {
    let p = std::env::temp_dir().join(format!("probe-{}.json", std::process::id()));
    std::fs::File::create_new(&p)
        .unwrap()
        .write_all(&fixture(PROBE))
        .unwrap();
    let status = std::process::Command::new(env!("CARGO_BIN_EXE_fm1-flow-lab"))
        .arg(&p)
        .status()
        .unwrap();
    std::fs::remove_file(p).unwrap();
    assert!(status.success());
}
#[test]
fn stereo_contract() {
    let mut a = host(&PROBE.replace(
        "local.get 3 local.get $v f32.store",
        "local.get 3 local.get $v f32.neg f32.store",
    ))
    .unwrap();
    a.on(60, 100).unwrap();
    for n in [128, 256, 512, 1024] {
        let mut out = vec![0.; n * 2];
        assert_eq!(a.render_interleaved(&mut out).unwrap(), n);
        assert!(out.chunks_exact(2).all(|p| p == [0.0625, -0.0625]));
    }
    let mut odd = [9.; 3];
    assert!(a.render_interleaved(&mut odd).is_err());
    assert_eq!(odd, [0.; 3]);
}
#[test]
fn invalid_metadata_and_gzip() {
    let mut j: serde_json::Value = serde_json::from_slice(&fixture(PROBE)).unwrap();
    for (key, value) in [
        ("default", json!(2)),
        ("id", json!(1)),
        ("stepped", json!(true)),
    ] {
        let mut bad = j.clone();
        let mut meta: serde_json::Value =
            serde_json::from_str(j["metadata"].as_str().unwrap()).unwrap();
        meta["params"][0][key] = value;
        bad["metadata"] = json!(meta.to_string());
        assert!(PluginExport::parse(&bad.to_string().into_bytes()).is_err());
    }
    j["wasm"] = json!(pack(&vec![0; 1048577]));
    assert!(PluginExport::parse(&j.to_string().into_bytes()).is_err());
}
