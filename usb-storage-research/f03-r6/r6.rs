include!("observe.inc");
// Interpreter observer: log actual bus accesses, independent of instruction encoding.
use fm1_core::{Bus, Cpu};
use fm1_soc::{Soc, RAM_BASE, VEC_BASE, XIP_BASE};
use std::fs;
const U: u32 = 0x11800;
struct Watch {
    soc: Soc,
    cycle: u32,
    pc: u32,
    ep: u32,
    ptr: [u32; 11],
    command: u32,
}
impl Watch {
    fn log(&self, op: &str, a: u32, v: u32) {
        if (U..U + 64).contains(&a) {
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
fn main() {
    let code = fs::read("guest.bin").unwrap();
    let stop = XIP_BASE
        + fs::read_to_string("main.len")
            .unwrap()
            .parse::<u32>()
            .unwrap();
    let cut = std::env::args().nth(1).unwrap().parse::<usize>().unwrap();
    assert!([0, 8].contains(&cut));
    let mut soc = Soc::new(512 * 1024, code);
    soc.periph.hz = 1_000_000;
    let mut w = Watch {
        soc,
        cycle: 0,
        pc: 0,
        ep: 0,
        ptr: [0; 11],
        command: 0,
    };
    let mut cpu = Cpu::new(XIP_BASE);
    let limit = if std::env::args().nth(2).as_deref() == Some("short") {
        100
    } else {
        100000
    };
    let initial_flash = w.soc.flash.mem.clone();
    let mut delayed = None;
    let mut steps = 0;
    for (generation, volume) in ["A", "B", "A"].iter().enumerate() {
        let disk = fs::read(format!("media/AUD005-{volume}.img")).unwrap();
        let mut attached = generation != 0;
        if attached {
            w.soc.attach_host(disk.clone());
        }
        w.ep = 0;
        w.ptr.fill(0);
        println!("SESSION {generation} {volume} {steps} {:08x}", cpu.pc);
        let mut published = false;
        let mut lost = None;
        let mut packets = 0;
        let mut irq_count = 0;
        let mut retries = 0;
        let mut prev = 0;
        loop {
            if let Some((irq, prio)) = w.soc.pending_irq() {
                if cpu.irq_ready(prio) {
                    let h = w.soc.read32(VEC_BASE + 4 * irq as u32);
                    assert_eq!((irq, h), (9, XIP_BASE + 40960));
                    println!("{} {:08x} IRQ {irq:08x} {h:08x}", steps, cpu.pc);
                    cpu.interrupt(h, prio);
                    irq_count += 1;
                }
            }
            w.cycle = steps;
            w.pc = cpu.pc;
            w.command = 0;
            cpu.step(&mut w).unwrap();
            w.soc.advance(1);
            steps += 1;
            assert_eq!(w.soc.resets, 0);
            assert!(w.soc.unknown_accesses().is_empty(), "UNKNOWN_MMIO");
            assert_eq!(w.soc.flash.revision, 0);
            if steps >= 3 {
                assert_eq!(w.soc.ram.read32(0x3020), 0xc0ffee);
            }
            if !attached && w.soc.ram.read32(0x3030) == 1 {
                assert_eq!(w.soc.read32(U), 0);
                assert!(!w.soc.usb.cable);
                w.soc.attach_host(disk.clone());
                attached = true;
                println!("PORT COMPUTER_UNPLUGGED->STICK step={steps}");
            }
            if w.soc.ram.read32(0x302c) != 0 {
                println!("GUEST_REJECT steps={steps} tag={}", cpu.regs[8]);
                assert!(
                    !published && w.soc.host_matches(&disk) && initial_flash == w.soc.flash.mem
                );
                std::process::exit(42);
            }
            if delayed.is_some() && w.command == 0x0e01 {
                let prior = w.soc.ram.read32(256);
                assert!(!w.soc.retry_host_csw(delayed.take().unwrap()));
                assert_eq!(prior, w.soc.ram.read32(256));
                println!("LATE_CSW rejected step={steps}");
            }
            assert!(steps < limit, "STEP_LIMIT");
            assert!(
                cpu.pc != w.pc,
                "hang pc={:x} prev={:x} regs={:x?}",
                w.pc,
                prev,
                cpu.regs
            );
            prev = w.pc;
            let epoch = generation as u32 + 1;
            if !published && w.soc.ram.read32(0x3010) == epoch {
                assert_eq!(w.soc.ram.read32(0x3000), epoch);
                assert_eq!(w.soc.ram.read32(0x3014), epoch - 1);
                assert_eq!(w.soc.ram.read32(0x301c), epoch - 1);
                for i in 0..2 {
                    let len = w.soc.ram.read32(0x3004 + 4 * i);
                    assert!((1..=2048).contains(&len));
                    let data: Vec<_> = (0..len)
                        .map(|p| w.soc.ram.read8(4096 + 2048 * i + p))
                        .collect();
                    print!("WAV {i} ");
                    for b in data {
                        print!("{b:02x}");
                    }
                    println!();
                }
                println!("FILES {epoch} {steps} old={} IRQ={irq_count}", epoch - 1);
                published = true;
            }
            // Trigger only on completed SIE writes for the extra in-flight CBW.
            if published && generation < 2 && cpu.regs[8] == 21 {
                if w.command == 0x1420 && lost.is_none() {
                    packets += 1;
                }
                if lost.is_some() && w.command == 0x5400 {
                    retries += 1;
                }
                let target = if generation == 0 { cut } else { 3 };
                let boundary = if target == 0 { 0x0e02 } else { 0x1410 };
                if lost.is_none() && w.ep == 2 && packets == target && w.command == boundary {
                    assert!(w.soc.host_matches(&disk));
                    if packets == 8 {
                        delayed = Some(w.soc.delay_host_csw().unwrap());
                    }
                    w.soc.disconnect_host();
                    assert_eq!(w.soc.read32(U + 40), 0);
                    assert_eq!(w.soc.read32(U + 4), 0);
                    println!("CUT {steps} packets={packets} pc={:08x}", cpu.pc);
                    lost = Some(steps);
                }
                if let Some(at) = lost {
                    assert_eq!(w.soc.pending_irq(), None);
                    assert!(steps - at < 256);
                    if w.soc.ram.read32(0x3018) == epoch + 1 {
                        assert_eq!(retries, 16);
                        assert_eq!(w.soc.ram.read32(0x3000), 0);
                        assert_eq!(w.soc.ram.read32(0x3010), 0);
                        println!("INVALID {steps} elapsed={} retries={retries}", steps - at);
                        break;
                    }
                }
            }
            if cpu.pc == stop {
                assert!(published && generation == 2 && w.soc.host_matches(&disk));
                println!(
                    "END steps={steps} lcd_frames={} lcd_rev={} samples={}",
                    w.soc.lcd.frames,
                    w.soc.lcd.revision,
                    w.soc.periph.audio.len()
                );
                break;
            }
        }
        assert!(cpu.irq_levels.is_empty());
        assert_eq!(initial_flash, w.soc.flash.mem);
        observe(&w.soc);
        println!("CONTINUITY steps={steps} resets=0 sentinel=c0ffee flash=unchanged");
    }
}
