// Laboratory C ABI for the single-threaded, trusted Python driver.
use fm1_core::Bus;
use fm1_soc::{usb::USB_LO as U, Soc, RAM_BASE, VEC_BASE, XIP_BASE};
use std::cell::Cell;
type Hook = unsafe extern "C" fn(*const u8, *const u8, usize, *mut u8) -> i32;
thread_local! { static HOOK: Cell<Option<Hook>> = const { Cell::new(None) }; }
fn stage(c: &[u8; 31], data: &[u8]) -> Option<[u8; 13]> {
    let hook = HOOK.with(Cell::get)?;
    let mut csw = [0; 13];
    let rc = unsafe { hook(c.as_ptr(), data.as_ptr(), data.len(), csw.as_mut_ptr()) };
    (rc == 0).then_some(csw)
}
include!("boot04.inc");
type Publish = unsafe extern "C" fn(*const u8, u64) -> i32;

// Only cpu.step calls Bus. Observe traffic without synthesizing register accesses.
struct Watch {
    soc: Soc,
    pc: u32,
    step: u32,
    ep: u32,
    tx: u32,
    rx: u32,
    count: u32,
    sends: usize,
    reads: usize,
}
macro_rules! watch {
    ($read:ident,$write:ident,$t:ty) => {
        fn $read(&mut self, a: u32) -> $t {
            self.soc.$read(a)
        }
        fn $write(&mut self, a: u32, v: $t) {
            self.soc.$write(a, v);
            let b = v as u32;
            if a == U + 28 {
                self.tx = b;
            }
            if a == U + 40 {
                self.rx = b;
            }
            if a == U + 12 {
                self.count = b;
            }
            if a == U + 4 {
                if b >> 8 == 14 {
                    self.ep = b & 255;
                }
                let (ptr, len) = match (self.ep, b) {
                    (1, 0x1101) => {
                        self.sends += 1;
                        (self.tx, self.count)
                    }
                    (2, 0x1420) => {
                        self.reads += 1;
                        (self.rx, if self.rx == RAM_BASE + 256 { 13 } else { 64 })
                    }
                    _ => return,
                };
                assert!(len <= 64);
                print!(
                    "CPU {} pc={:08x} MMIO {:x}={b:04x} EP{} DMA {ptr:08x} ",
                    self.step, self.pc, a, self.ep
                );
                for i in 0..len {
                    print!("{:02x}", self.soc.ram.read8(ptr - RAM_BASE + i));
                }
                println!();
            }
        }
    };
}
impl Bus for Watch {
    watch!(read8, write8, u8);
    watch!(read16, write16, u16);
    watch!(read32, write32, u32);
    fn fetch32(&mut self, a: u32) -> u32 {
        self.soc.fetch32(a)
    }
}

fn run(
    image: &[u8],
    output: &mut [u8],
    mode: u32,
    profile: u32,
    mut token: [u8; 32],
    publish: Publish,
) -> i32 {
    let kind = match mode {
        0 => 3,
        1 | 6 | 8 | 9 | 10 | 12 => 0,
        2 => 6,
        3 => 2,
        4 => 4,
        5 => 5,
        7 => 7,
        11 => 8,
        13 | 14 => 1,
        _ => return -1,
    };
    assert!(profile < 4);
    let irq = profile & 1 != 0;
    let programs: [(&[u8], u32); 18] = include!("programs.inc");
    let (code, len) = programs[kind + if irq { 9 } else { 0 }];
    let rw = mode != 0 && mode != 3;
    let m = boot(
        if profile < 2 { "OLD" } else { "NEW" },
        code,
        image.to_vec(),
        rw.then_some(token),
    );
    let mut cpu = m.cpu;
    let mut w = Watch {
        soc: m.soc,
        pc: 0,
        step: 0,
        ep: 0,
        tx: 0,
        rx: 0,
        count: 0,
        sends: 0,
        reads: 0,
    };
    let initial = w.soc.flash.mem.clone();
    let tick = w.soc.periph.hz / 1_000_000;
    w.soc
        .periph
        .schedule(tick * 400, Action::Enc { enc: 2, clicks: 1 });
    let mut irqs = 0;
    let mut epoch = None;
    while cpu.pc != XIP_BASE + len {
        assert!(w.step < 50000 && !w.soc.cpu1_release && !w.soc.cpu1_running);
        if let Some((irq, prio)) = w.soc.pending_irq() {
            if cpu.irq_ready(prio) {
                let handler = w.soc.read32(VEC_BASE + 4 * irq as u32);
                assert_eq!((irq, handler), (9, XIP_BASE + 40960));
                cpu.interrupt(handler, prio);
                irqs += 1;
            }
        }
        w.pc = cpu.pc;
        cpu.step(&mut w).unwrap();
        w.step += 1;
        w.soc.advance(tick);
        assert!(w.soc.flash.ops == 0 && w.soc.unknown_accesses().is_empty());
        assert!(
            w.soc.resets == 0 && !w.soc.reset_due() && w.soc.ram.read32(0x302c) == 0,
            "guest rejected at {:x} step {} regs {:x?}",
            w.pc,
            w.step,
            cpu.regs
        );
        if epoch.is_none() {
            epoch = w.soc.f04_epoch();
        }
    }
    let epoch = epoch.unwrap();
    let s = &mut w.soc;
    assert!(cpu.irq_levels.is_empty() && initial == s.flash.mem && s.host_matches(image));
    assert_eq!(s.ro_violation(), mode == 0);
    assert_eq!(s.ram.read32(0x3010), 1);
    assert_eq!(irq, irqs > 0);
    let counts = match mode {
        0 | 4 | 5 => (1, 0),
        2 => (8, 0),
        3 => (1, 17),
        11 => (17, 0),
        _ => (17, 1),
    };
    assert_eq!((w.sends, w.reads), counts);
    let csw = s.ram.read32(0x3014);
    assert_eq!(csw, if w.reads > 0 { 73 } else { 0 });
    println!(
        "END mode={mode} steps={} irq={irqs} CPU1=0 NOR=unchanged out={} in={} guest_csw_tag={csw}",
        w.step, w.sends, w.reads
    );
    if mode == 3 {
        for (i, b) in output.iter_mut().enumerate() {
            *b = s.ram.read8(4096 + i as u32);
        }
        return 0;
    }
    // Post-CSW events. Mode 7 reset was executed by guest before reaching stop.
    let original = token;
    let mut presented = epoch;
    match mode {
        6 => s.disconnect_host(),
        8 | 14 => s.cancel_f04(),
        9 => {
            s.disconnect_host();
            s.attach_host(image.to_vec());
            assert!(s.host_matches(image));
        }
        10 => token[0] ^= 1,
        12 => presented += 1,
        _ => (),
    }
    let current = s.f04_epoch().unwrap();
    assert_eq!(epoch != current, matches!(mode, 2 | 6 | 7 | 9));
    let accept = s.take_f04(token, presented);
    assert!(!s.take_f04(original, epoch));
    println!(
        "GATE captured={epoch} presented={presented} live={current} accepted={accept} reuse=false"
    );
    assert_eq!(accept, matches!(mode, 1 | 13));
    // No yield/queue between single-use check and R11 commit. Single-threaded.
    if accept {
        unsafe { publish(token.as_ptr(), epoch) }
    } else {
        1
    }
}

/// Safety: trusted synchronous driver provides 34603008, 1024 (writable), 32 bytes respectively.
#[no_mangle]
pub unsafe extern "C" fn exercise_f04(
    image: *const u8,
    output: *mut u8,
    mode: u32,
    profile: u32,
    binding: *const u8,
    hook: Hook,
    publish: Publish,
) -> i32 {
    assert!(HOOK.with(|h| h.replace(Some(hook))).is_none());
    let rc = run(
        std::slice::from_raw_parts(image, 34603008),
        std::slice::from_raw_parts_mut(output, 1024),
        mode,
        profile,
        *(binding as *const [u8; 32]),
        publish,
    );
    HOOK.with(|h| h.set(None));
    rc
}

// Borrow the already locked, sandboxed fd. Finish each phase before selector publication.
// Write the extension first so ENOSPC on growth cannot overwrite an existing prefix.
#[no_mangle]
pub unsafe extern "C" fn persist(fd: i32, offset: u64, buf: *const u8, len: usize) -> i32 {
    use std::{
        fs::File,
        mem::ManuallyDrop,
        os::unix::{fs::FileExt, io::FromRawFd},
    };
    let file = ManuallyDrop::new(File::from_raw_fd(fd));
    let data = std::slice::from_raw_parts(buf, len);
    let result = (|| -> std::io::Result<()> {
        for (i, page) in data.chunks(4096).enumerate().rev() {
            file.write_all_at(page, offset + 4096 * i as u64)?;
        }
        file.sync_all()
    })();
    result.err().map_or(0, |e| e.raw_os_error().unwrap_or(5))
}
