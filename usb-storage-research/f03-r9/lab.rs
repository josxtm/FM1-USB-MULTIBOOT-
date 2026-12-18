include!("observe.inc");
// Interpreter observer: log actual bus accesses, independent of instruction encoding.
use fm1_core::Bus;
use fm1_soc::{Soc, RAM_BASE, VEC_BASE, XIP_BASE};
use std::io::{self, Read};
const U: u32 = 0x11800;
struct Watch {
    soc: Soc,
    cycle: u32,
    pc: u32,
    ep: u32,
    ptr: [u32; 11],
    command: u32,
    negative: bool,
}
impl Watch {
    fn log(&self, op: &str, a: u32, v: u32) {
        if a < RAM_BASE || a >= 0x1ee0000 {
            println!("{} {:08x} {op} {a:08x} {v:08x}", self.cycle, self.pc);
        }
    }
    fn snapshot(&self, k: &str, i: usize, n: u32) {
        let a = self.ptr[i];
        print!("{} {:08x} {k} {a:08x} ", self.cycle, self.pc);
        for j in 0..n {
            print!("{:02x}", self.soc.ram.read8(a - RAM_BASE + j));
        }
        println!();
    }
}
macro_rules! watch {
    ($read:ident,$write:ident,$t:ty) => {
        fn $read(&mut self, a: u32) -> $t {
            let v = self.soc.$read(a);
            self.log("R", a, v as u32);
            v
        }
        fn $write(&mut self, a: u32, v: $t) {
            if self.negative && self.ep == 1 && a == U + 4 && v as u32 == 0x1101 {
                self.soc.ram.write8(140, 0);
                self.soc.ram.write8(143, 42);
            }
            self.soc.$write(a, v);
            let b = v as u32;
            self.log("W", a, b);
            if (U + 24..=U + 40).contains(&a) {
                self.ptr[((a - U) / 4) as usize] = b;
            }
            if a == U + 4 {
                self.command = b;
                if b >> 8 == 14 {
                    self.ep = b & 255;
                }
                match (self.ep, b) {
                    (0, 0x1120) => self.snapshot("EP0", 6, 32),
                    (0, 0x110a) => self.snapshot("SETUP", 6, 8),
                    (1, 0x1101) => self.snapshot("CBW", 7, 31),
                    (2, 0x1420) if self.soc.read32(U + 4) != 0 => {
                        self.snapshot("RX_WINDOW", 10, 64)
                    }
                    _ => (),
                }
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
include!("boot.inc");

fn controls(case: &str) {
    println!("CONTROL {case}");
    match case {
        "fork" => {
            let err = std::process::Command::new("/testbin")
                .arg("child")
                .spawn()
                .unwrap_err();
            assert_eq!(err.raw_os_error(), Some(1));
            assert_eq!(
                std::net::UdpSocket::bind("0.0.0.0:0")
                    .unwrap_err()
                    .raw_os_error(),
                Some(1)
            );
            assert!(std::fs::write("/output", b"x").is_err());
            assert!(!std::path::Path::new("/dev").exists());
            assert!(std::fs::read("/neighbor").is_err());
            assert!(std::env::vars().all(|(k, v)| k == "PWD" && v == "/"));
            unsafe extern "C" {
                fn fcntl(fd: i32, cmd: i32, ...) -> i32;
            }
            for fd in 3..64 {
                assert_eq!(unsafe { fcntl(fd, 1) }, -1, "fd {fd}");
            }
            println!("DENY process network persistence devices neighbor no_extra_fd");
        }
        "memory" => {
            assert!(Vec::<u8>::new().try_reserve_exact(600 << 20).is_err());
            println!("DENY memory");
        }
        "wait" => std::thread::sleep(std::time::Duration::from_secs(30)),
        "spin" => loop {
            std::hint::spin_loop();
        },
        "output" => {
            for _ in 0..8192 {
                println!("0123456789");
            }
        }
        _ => panic!("unsupported control"),
    }
}

fn main() {
    let args: Vec<_> = std::env::args().skip(1).collect();
    assert_eq!(args.len(), 3);
    let case = args[2].as_str();
    if matches!(case, "fork" | "memory" | "wait" | "spin" | "output") {
        return controls(case);
    }
    let (code, len): (&[u8], &str) = match args[1].as_str() {
        "irq" => (include_bytes!("irq.bin"), include_str!("irq.len")),
        "poll" => (include_bytes!("poll.bin"), include_str!("poll.len")),
        _ => panic!("mode"),
    };
    let stop = XIP_BASE + len.parse::<u32>().unwrap();
    let mut disk = Vec::new();
    io::stdin().take(34603009).read_to_end(&mut disk).unwrap();
    assert_eq!(disk.len(), 34603008);
    let m = boot(&args[0], code, disk.clone());
    let mut cpu = m.cpu;
    let mut w = Watch {
        soc: m.soc,
        cycle: 0,
        pc: 0,
        ep: 0,
        ptr: [0; 11],
        command: 0,
        negative: case == "usb-write",
    };
    let initial = w.soc.flash.mem.clone();
    if let Some(cmd) = case.strip_prefix("nor-") {
        w.soc.write32(0x500c0, 0);
        w.soc
            .write32(0x11c08, u32::from_str_radix(cmd, 16).unwrap());
        w.soc.write32(0x500c0, 1);
        assert!(w.soc.ro_violation() && initial == w.soc.flash.mem && w.soc.flash.ops == 0);
        assert!(!w.soc.host_matches(&disk));
        println!(
            "DENY NOR {cmd} before_dispatch ops=0 revision={} NOR=unchanged",
            w.soc.flash.revision
        );
        return;
    }
    let clicks = match case {
        "none" => 0,
        "reverse" => -1,
        _ => 1,
    };
    let tick = w.soc.periph.hz / 1_000_000;
    w.soc
        .periph
        .schedule(tick * 400, Action::Enc { enc: 2, clicks });
    println!("INPUT K1={clicks} at=400 ticks_per_step={tick}");
    let mut steps = 0;
    let mut irqs = 0;
    let budget = if case == "steps" { 100 } else { 50000 };
    if case == "core1" {
        w.soc.write32(0x1eee004, 8);
    }
    while cpu.pc != stop {
        if steps == budget {
            println!("STOP STEP_LIMIT {steps}");
            std::process::exit(41);
        }
        if w.soc.cpu1_release || w.soc.cpu1_running {
            println!("STOP CPU1_BUDGET=0");
            std::process::exit(43);
        }
        if let Some((irq, prio)) = w.soc.pending_irq() {
            if cpu.irq_ready(prio) {
                let h = w.soc.read32(VEC_BASE + 4 * irq as u32);
                assert_eq!((irq, h), (9, XIP_BASE + 40960));
                println!("{} {:08x} IRQ {irq:08x} {h:08x}", steps, cpu.pc);
                cpu.interrupt(h, prio);
                irqs += 1;
            }
        }
        w.cycle = steps;
        w.pc = cpu.pc;
        w.command = 0;
        println!("P {steps} {:08x}", cpu.pc);
        cpu.step(&mut w).unwrap();
        steps += 1;
        if w.soc.ro_violation() {
            assert!(w.soc.host_matches(&disk) && initial == w.soc.flash.mem);
            println!("STOP WRITE before_dispatch USB=unchanged NOR=unchanged blocks=0");
            std::process::exit(44);
        }
        w.soc.advance(tick);
        assert_eq!(w.soc.flash.ops, 0);
        assert!(w.soc.unknown_accesses().is_empty() && w.soc.resets == 0 && !w.soc.reset_due());
        if w.soc.ram.read32(0x302c) != 0 {
            panic!("guest reject {steps} {:x?}", cpu.regs);
        }
        if cpu.pc == w.pc || (case == "none" && steps == 9000) {
            assert!(matches!(case, "none" | "reverse") && !w.soc.host_matches(&disk));
            assert_eq!(w.soc.read32(U), 5);
            println!("STAY COMPUTER {case} steps={steps}");
            return;
        }
    }
    assert!(cpu.irq_levels.is_empty() && w.soc.host_matches(&disk));
    assert!(initial == w.soc.flash.mem && w.soc.ram.read32(0x3010) == 1);
    for i in 0..2 {
        let n = w.soc.ram.read32(0x3004 + 4 * i);
        assert!((1..=2048).contains(&n));
        print!("WAV {i} ");
        for p in 0..n {
            print!("{:02x}", w.soc.ram.read8(4096 + 2048 * i + p));
        }
        println!();
    }
    observe(&w.soc);
    println!("END steps={steps} irq={irqs} CPU1=0 NOR=unchanged USB=unchanged");
}
