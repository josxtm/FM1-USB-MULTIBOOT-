// Static parser only. No Soc, Machine, CPU, keys, payload output or writes.
use fm1_soc::{fwsc, FlashPart};
use std::io::{self, Read};
fn main() {
    let mut pkg = Vec::new();
    io::stdin().take(915845).read_to_end(&mut pkg).unwrap();
    assert_eq!(pkg.len(), 915844);
    let u = fwsc::unpack(&pkg).expect("FWSC");
    assert_eq!(u.identity, "FM-1_827000200");
    let app = u.entry("app.bin").expect("app.bin");
    assert!(app.size > 0 && app.offset.checked_add(app.size).unwrap() <= u.xip.len());
    println!(
        "{} raw={} area={} xip={} app_offset={} app_size={}",
        u.identity,
        u.raw.len(),
        u.area,
        u.xip.len(),
        app.offset,
        app.size
    );
    for part in ["old", "new"] {
        println!("{} {:02X?}", part, FlashPart::parse(part).unwrap().jedec());
    }
    println!("STRUCTURE_ONLY / BLOCKED_PROFILE / NOT_EXECUTED");
}
