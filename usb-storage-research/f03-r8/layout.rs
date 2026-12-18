// No Machine or CPU. Build the application handoff from the exact package in memory.
use fm1_soc::{fwsc, Board, Stock, FLASH_SIZE, XIP_BASE};
use std::io::{self, Read};

fn plan(pkg: &[u8]) -> Stock {
    let u = fwsc::unpack(pkg).expect("FWSC");
    assert_eq!(u.identity, "FM-1_827000200");
    assert_eq!((u.area, u.end, u.raw.len()), (0x4000, 0xdc000, 0xdc000));
    assert!(u.res.is_none() && fwsc::flash_key(&u.raw) == Some(u.key));
    let usr = fwsc::usr_offset(&u);
    assert_eq!(usr, Some(0xea000));
    let mut entries = u.dir.iter().filter(|h| h.name == "app.bin");
    let app = entries.next().unwrap();
    assert!(entries.next().is_none());
    assert_eq!((app.offset, app.size), (0x120, 880572));
    let entry = XIP_BASE + app.offset as u32;
    let flash = fwsc::full_flash(&u.raw, FLASH_SIZE);
    assert_eq!(&flash[..u.raw.len()], u.raw);
    assert!(fwsc::lab_xip_matches(&flash, &u.xip, u.key));
    Stock {
        xip: u.xip,
        flash,
        entry,
        board: Board::Fm1,
        identity: u.identity,
        key: u.key,
        app_end: u.end,
        usr,
        usr_layout: fwsc::UsrLayout::FM1,
    }
}
fn main() {
    let mut data = Vec::new();
    io::stdin().take(915845).read_to_end(&mut data).unwrap();
    assert_eq!(data.len(), 915844);
    let st = plan(&data);
    assert!(fm1_soc::lab_handoff_valid(&st));
    println!("SPL app handoff validated 56B r0=01c7fc00 trim=reference MAC=FF");
    println!(
        "{} PC={:08x} verified_XIP={} NOR={} USR=ea000 erased_tail=dc000..100000",
        st.identity,
        st.entry,
        st.xip.len(),
        st.flash.len()
    );
    // Negative controls touch only detached synthetic scratch copies.
    let mut scratch = vec![0; 0xd8000];
    let mut tail = fwsc::lab_synthetic_flash(&scratch);
    scratch[0x120] = 1;
    assert!(!fwsc::lab_xip_matches(&tail, &scratch, 0));
    scratch[0x120] = 0;
    tail[0xea000] = 0;
    assert!(!fwsc::lab_xip_matches(&tail, &scratch, 0));
    println!("mismatched XIP and nonblank USR rejected / STATIC_ONLY / NOT_EXECUTED");
}
