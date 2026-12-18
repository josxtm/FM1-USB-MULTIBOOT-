use fm1_soc::{
    fwsc,
    machine::{Machine, Options, BOOT_PARAMS, RAM_SIZE},
    Action, Board, FlashPart, Stock,
};

fn boot(profile: &str, code: &[u8], disk: Vec<u8>) -> Machine {
    let (flash_part, id) = match profile {
        "OLD" => (FlashPart::P25q80, [0x85, 0x60, 0x14]),
        "NEW" => (FlashPart::Uc25hq80, [0xb3, 0x60, 0x14]),
        _ => panic!("UNKNOWN_PROFILE"),
    };
    let mut xip = vec![0; 0xd8000];
    xip[..code.len()].copy_from_slice(code);
    let flash = fwsc::lab_synthetic_flash(&xip);
    assert!(fwsc::lab_xip_matches(&flash, &xip, 0));
    let st = Stock {
        xip,
        flash,
        entry: XIP_BASE + 0x120,
        board: Board::Fm1,
        identity: "SYNTHETIC".into(),
        key: 0,
        app_end: 0xdc000,
        usr: Some(0xea000),
        usr_layout: fwsc::UsrLayout::FM1,
    };
    let options = Options {
        ram_size: RAM_SIZE,
        mhz: 360,
        strict: true,
        user: true,
        lcd_timed: true,
        sfc: true,
        jit: false,
        skip_idle: false,
        cpu1_survives: false,
        flaky_core1: None,
        flash_part,
    };
    let mut m = Machine::from_stock(st, &options);
    assert_eq!(m.cpu.pc, 0x02000120);
    assert_eq!(m.cpu.regs[0], BOOT_PARAMS);
    assert!(m.cpu1.is_none() && m.changed_sectors().is_empty());
    let s = &mut m.soc;
    s.stage_ro(disk);
    for (a, v) in [
        (BOOT_PARAMS, BOOT_PARAMS + 24),
        (BOOT_PARAMS + 4, 0x4000),
        (BOOT_PARAMS + 8, XIP_BASE),
        (0x40300, 3),
        (0x4030c, 0x020d8000),
        (0x40308, 0x07ffffff),
    ] {
        assert_eq!(s.read32(a), v);
    }
    assert!(s.flash.mem[0xdc000..].iter().all(|&b| b == 255));
    s.write32(0x500c0, 0);
    s.write32(0x11c08, 0x9f);
    s.write32(0x11c00, 0x1000);
    let actual: [u8; 3] = std::array::from_fn(|_| {
        s.write32(0x11c08, 0);
        s.read32(0x11c08) as u8
    });
    s.write32(0x500c0, 1);
    s.write32(0x11c00, 0);
    assert_eq!(id, actual);
    assert!(!s.ro_violation());
    println!(
        "BOOT {profile} RDID={:02X}{:02X}{:02X} PC=02000120 r0=01c7fc00 SFC=020d8000 USR=FF",
        id[0], id[1], id[2]
    );
    m
}
