//! Interpreter observer: log actual bus accesses, independent of instruction encoding.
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
                if b >> 8 == 14 {
                    self.ep = b & 255;
                }
                match (self.ep, b) {
                    (0, 0x1120) => self.snapshot("EP0", 6, 32),
                    (0, 0x110a) => self.snapshot("SETUP", 6, 8),
                    (1, 0x1101) => self.snapshot("CBW", 7, 31),
                    (2, 0x1420) => self.snapshot("RX_WINDOW", 10, 64),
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
    let mut soc = Soc::new(512 * 1024, code);
    soc.periph.hz = 1_000_000; // synthetic time base: one millisecond per 1000 steps

    let mut w = Watch {
        soc,
        cycle: 0,
        pc: 0,
        ep: 0,
        ptr: [0; 11],
    };
    for (generation, volume) in ["A", "B", "A"].iter().enumerate() {
        let disk = fs::read(format!("media/AUD005-{volume}.img")).unwrap();
        w.soc.attach_host(disk.clone());
        w.ep = 0;
        w.ptr.fill(0);
        println!("SESSION {generation} {volume}");
        let mut cpu = Cpu::new(XIP_BASE);
        let mut steps = 0;
        while cpu.pc != stop {
            if let Some((irq, prio)) = w.soc.pending_irq() {
                if cpu.irq_ready(prio) {
                    let h = w.soc.read32(VEC_BASE + 4 * irq as u32);
                    assert_eq!((irq, h), (9, XIP_BASE + 40960));
                    println!("{} {:08x} IRQ {irq:08x} {h:08x}", steps, cpu.pc);
                    cpu.interrupt(h, prio);
                }
            }
            w.cycle = steps;
            w.pc = cpu.pc;
            cpu.step(&mut w).unwrap();
            w.soc.advance(1);
            steps += 1;
            assert!(steps < 20000);
        }
        assert_eq!(w.soc.ram.read32(384), 0xdeadbeef);
        assert!(w.soc.host_matches(&disk));
        assert!(cpu.irq_levels.is_empty());
        println!("steps {steps} end {stop:08x}");
        for (file, p, n) in [("result.bin", 512, 6144), ("csw.bin", 8208, 192)] {
            fs::write(
                format!("{generation}-{file}"),
                (p..p + n).map(|i| w.soc.ram.read8(i)).collect::<Vec<_>>(),
            )
            .unwrap();
        }
        w.soc.disconnect_host();
        assert_eq!(w.soc.pending_irq(), None);
        assert_eq!(w.soc.read32(U + 40), 0);
    }
}
