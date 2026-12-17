//! Execute only the synthetic unrolled guest. Never inject register or DMA values.
use fm1_core::Cpu;
use fm1_soc::{Soc, XIP_BASE};
use std::fs;
fn bytes(s: &Soc, p: u32, n: u32) -> Vec<u8> {
    (p..p + n).map(|i| s.ram.read8(i)).collect()
}
fn main() {
    let code = fs::read("guest.bin").unwrap();
    let disk = fs::read("medium.img").unwrap();
    let mut soc = Soc::new(65536, code.clone());
    soc.attach_host(disk);
    let mut cpu = Cpu::new(XIP_BASE);
    let mut steps = 0;
    let mut ep = 0;
    while cpu.pc != XIP_BASE + code.len() as u32 {
        let pc = cpu.pc;
        let i = (pc - XIP_BASE) as usize;
        let op = u16::from_le_bytes([code[i], code[i + 1]]);
        let addr = match op {
            0x60c3 | 0x60c2 => cpu.regs[4],
            0xecd5 => cpu.regs[1] - 544,
            _ => 0,
        };
        let v = cpu.regs[(op & 15) as usize];
        cpu.step(&mut soc).unwrap();
        steps += 1;
        assert!(steps < 10000 && cpu.pc > pc);
        if (0x11800..=0x11820).contains(&addr) {
            if op == 0xecd5 {
                println!("{pc:08x} R {addr:08x} {:08x}", cpu.regs[2]);
                if addr == 0x11804 {
                    assert_ne!(cpu.regs[2] & 0x8000, 0)
                }
            } else {
                println!("{pc:08x} W {addr:08x} {v:08x}");
                if addr == 0x11804 {
                    if v >> 8 == 14 {
                        ep = v & 255
                    }
                    let packet = match (ep, v) {
                        (0, 0x110a) => Some(("SETUP", 0, 8)),
                        (0, 0x1120) => Some(("EP0", 0, 32)),
                        (1, 0x1101) => Some(("CBW", 128, 31)),
                        (1, 0x1420) => Some(("RX", 256, 64)),
                        _ => None,
                    };
                    if let Some((kind, p, n)) = packet {
                        print!("{pc:08x} {kind} {:08x} ", fm1_soc::RAM_BASE + p);
                        for b in bytes(&soc, p, n) {
                            print!("{b:02x}")
                        }
                        println!();
                    }
                }
            }
        }
    }
    println!("steps {steps} end {:08x}", cpu.pc);
    fs::write("result.bin", bytes(&soc, 512, 2560)).unwrap();
    fs::write("csw.bin", bytes(&soc, 4112, 80)).unwrap();
}
