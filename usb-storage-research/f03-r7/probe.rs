include!("observe.inc");
// Only blank virtual chips. Never receives an FWSC.
use fm1_core::Bus;
use fm1_soc::{
    fwsc::UsrLayout,
    machine::{Machine, Options, BOOT_PARAMS, RAM_SIZE},
    Board, FlashPart, Stock, FLASH_SIZE, XIP_BASE,
};
fn main() {
    if std::env::args().nth(1).as_deref() == Some("sleep") {
        std::thread::sleep(std::time::Duration::from_secs(5));
        return;
    }
    assert!(std::fs::write("/test", b"x").is_err());
    for name in [
        "/proc",
        "/dev",
        "/sys",
        "/workspace",
        "/home",
        "/media",
        "/tmp",
    ] {
        assert!(!std::path::Path::new(name).exists());
    }
    assert!(std::net::UdpSocket::bind("192.0.2.1:0").is_err());
    let peer = std::net::UdpSocket::bind("0.0.0.0:0").unwrap();
    // Route lookup only. No datagram is sent.
    assert_eq!(
        peer.connect("192.0.2.1:9").unwrap_err().raw_os_error(),
        Some(101)
    );
    assert!(std::fs::read("/neighbor").is_err());
    println!("network=ENETUNREACH neighbor=denied");
    let mut buffer = Vec::<u8>::new();
    assert!(buffer.try_reserve_exact(600 << 20).is_err());
    println!("probe root=RO devices=absent 600MiB=denied");
    assert!(FlashPart::parse("UNKNOWN").is_none());
    for (name, expected) in [("old", [0x85, 0x60, 0x14]), ("new", [0xb3, 0x60, 0x14])] {
        let options = Options {
            ram_size: RAM_SIZE,
            mhz: 360,
            user: true,
            strict: true,
            lcd_timed: true,
            sfc: true,
            flash_part: FlashPart::parse(name).unwrap(),
            jit: false,
            skip_idle: false,
            cpu1_survives: false,
            flaky_core1: None,
        };
        // Same offsets, synthetic bytes only. No app instruction is dispatched.
        let st = Stock {
            xip: vec![0; 0xd8000],
            flash: vec![0xff; FLASH_SIZE],
            entry: XIP_BASE + 0x120,
            board: Board::Fm1,
            identity: "SYNTHETIC".into(),
            key: 0,
            app_end: 0xdc000,
            usr: Some(0xea000),
            usr_layout: UsrLayout::FM1,
        };
        let m = Machine::from_stock(st, &options);
        assert_eq!(m.cpu.pc, 0x02000120);
        assert_eq!(m.cpu.regs[0], BOOT_PARAMS);
        assert!(m.cpu1.is_none() && m.changed_sectors().is_empty());
        let mut soc = m.soc;
        assert_eq!(soc.read32(BOOT_PARAMS), BOOT_PARAMS + 24);
        assert_eq!(soc.read32(BOOT_PARAMS + 4), 0x4000);
        assert_eq!(soc.read32(BOOT_PARAMS + 8), XIP_BASE);
        assert_eq!(soc.read32(0x4030c), 0x020d8000);
        assert!(!soc.usb.cable);
        println!("synthetic layout PC=02000120 r0=01c7fc00 SFC=020d8000 no steps");
        let f = &mut soc.flash;
        let initial = f.mem.clone();
        f.set_cs(true);
        f.write(0x11c08, 0x9f);
        f.write(0x11c00, 0x1000);
        let id: [u8; 3] = std::array::from_fn(|_| {
            f.write(0x11c08, 0);
            f.read(0x11c08) as u8
        });
        f.set_cs(false);
        assert_eq!(id, expected);
        assert_eq!(initial, f.mem);
        soc.lcd.feed(0x2c, false);
        soc.lcd.feed(0xab, true);
        soc.lcd.feed(0xcd, true);
        assert_eq!(soc.lcd.fb[0], 0xabcd);
        soc.periph.audio.extend([1, -2]);
        observe(&soc);
        println!("synthetic {name} SPI RDID {id:02X?} unchanged");
    }
}
