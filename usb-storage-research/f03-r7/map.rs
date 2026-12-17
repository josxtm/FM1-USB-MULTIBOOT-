// Static image planner. No CPU, SoC, start, stock defaults, keys or image output.
use fm1_soc::{
    fwsc,
    machine::{BOOT_PARAMS, RAM_SIZE},
    Board, FLASH_SIZE, RAM_BASE, XIP_BASE, XIP_FLASH_OFFSET,
};
use std::io::{self, Read};
fn main() {
    let mut pkg = Vec::new();
    io::stdin().take(915845).read_to_end(&mut pkg).unwrap();
    assert_eq!(pkg.len(), 915844);
    let u = fwsc::unpack(&pkg).unwrap();
    assert_eq!(u.identity, "FM-1_827000200");
    assert_eq!(Board::of_identity(&u.identity), Board::Fm1);
    assert_eq!(u.area, XIP_FLASH_OFFSET);
    assert!(u.res.is_none() && u.raw.len() <= FLASH_SIZE);
    let mut apps = u.dir.iter().filter(|h| h.name == "app.bin");
    let app = apps.next().unwrap();
    assert!(apps.next().is_none());
    let end = app.offset.checked_add(app.size).unwrap();
    assert!(app.size > 0 && end <= u.xip.len() && u.area + end <= u.raw.len());
    assert_eq!(app.offset, 0x120);
    assert_eq!(u.end, 0xdc000);
    assert_eq!(fwsc::usr_offset(&u), Some(0xea000));
    assert!(fwsc::flash_key(&u.raw).is_some());
    let flash = fwsc::full_flash(&u.raw, FLASH_SIZE);
    assert_eq!(&flash[..u.raw.len()], u.raw);
    assert!(flash[u.raw.len()..].iter().all(|b| *b == 255));
    println!(
        "{} raw={:#x} NOR={:#x} area={:#x} protected_end={:#x} USR={:?} resources=none",
        u.identity,
        u.raw.len(),
        flash.len(),
        u.area,
        u.end,
        fwsc::usr_offset(&u)
    );
    println!(
        "RAM={:#x}..{:#x} boot_params={:#x} XIP={:#x}..{:#x} app={:#x}..{:#x} app_flash={:#x}",
        RAM_BASE,
        RAM_BASE as usize + RAM_SIZE,
        BOOT_PARAMS,
        XIP_BASE,
        XIP_BASE as usize + u.xip.len(),
        XIP_BASE as usize + app.offset,
        XIP_BASE as usize + end,
        u.area + app.offset
    );
    for id in [0x856014u32, 0xb36014] {
        let pos = u.xip[app.offset..end]
            .windows(4)
            .position(|w| w == id.to_le_bytes())
            .unwrap()
            + app.offset;
        println!(
            "XIP literal at {:#x} immediate_load={}",
            XIP_BASE as usize + pos,
            u.xip[pos - 2] & 0xf0 == 0xc0 && u.xip[pos - 1] == 0xff
        );
        let pc = XIP_BASE + pos as u32 - 2;
        let win = u64::from_le_bytes(u.xip[pos - 2..pos + 6].try_into().unwrap());
        let (width, kind) = fm1_core::decode_info(win, pc).unwrap();
        assert_eq!(width, 6);
        println!("static decoder pc={pc:#x} kind={kind} width={width}");
        let count = u.xip[app.offset..end]
            .windows(4)
            .filter(|w| *w == id.to_le_bytes())
            .count();
        println!("JEDEC={id:06X} literal_le32_count={count} STATIC_ONLY");
    }
    println!("UNKNOWN BLOCKED_PROFILE NOT_EXECUTED");
}
