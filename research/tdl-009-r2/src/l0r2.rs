//! l0fuzz [trials per encoding, default 20] [sequences, default 20000] [packages...]
//!
//! L0 differential test: instruction encodings swept from the corpus
//! images (linear decode of each XIP image), each placed alone in RAM (a block of one op: an
//! instruction without a micro-op follows it) and run from random register / flag / memory
//! states by upstream's interpreter (`Cpu::run_fast`, JIT off) and by the engine (precise mode),
//! one instruction; then random sequences of 2–6 non-jumping encodings, run to their end. After
//! each: registers, sp, rets, pc, flags, the construct state, the clock and RAM compared byte
//! for byte. Memory operands point into RAM half of the time (aligned or not), else anywhere
//! (peripherals, XIP, unmapped: the Soc answers on both sides).
use fm1_core::{Bus, Cpu};
use fm1_eng::engine::Engine;
use fm1_eng::harness::Snap;
use fm1_soc::Soc;
use std::collections::HashMap;
#[path = "../tdl_r2_budget.rs"] mod budget;
use budget::{align, Observation};

// The owned pair restores mapped Vec buffers before either field is destroyed.
struct L0Session { eng: Box<Engine>, soc: Soc }
impl Drop for L0Session {
    fn drop(&mut self) { self.eng.release(&mut self.soc); }
}

const RAM_BASE: u32 = 0x01c0_0000;
const CODE: u32 = RAM_BASE + 0x400;
const DATA: (u32, u32) = (RAM_BASE + 0x8_0000, RAM_BASE + 0xf_0000);

struct Rng(u64);
impl Rng {
    fn next(&mut self) -> u64 {
        self.0 ^= self.0 << 13;
        self.0 ^= self.0 >> 7;
        self.0 ^= self.0 << 17;
        self.0
    }
    fn u32(&mut self) -> u32 {
        self.next() as u32
    }
    fn below(&mut self, n: u32) -> u32 {
        (self.next() % n as u64) as u32
    }
}

fn word(r: &mut Rng) -> u32 {
    match r.below(9) {
        0..=3 => DATA.0 + r.below(DATA.1 - DATA.0 - 64) & if r.below(2) == 0 { !3 } else { !0 },
        4 => r.below(64),
        5 => 0x10000 + r.below(0x50000) & !3,
        // (M2d) floats an FPU op treats apart: the zeros, NaNs, infinities, equal numbers
        6 => [0, 0x8000_0000, 0x7f80_0001, 0xffc0_0000, 0x7f80_0000, 0xff80_0000, 0x3f80_0000, 0xbf80_0000][r.below(8) as usize],
        _ => r.u32(),
    }
}

fn main() {
    let a: Vec<String> = std::env::args().collect();
    let trials: u32 = a.get(1).map_or(20, |v| v.parse().unwrap());
    let nseq: u32 = a.get(2).map_or(20000, |v| v.parse().unwrap());
    let pkgs: Vec<String> = if a.len() > 3 { a[3..].to_vec() } else {
        // every package in ../corpus (the user's own firmware files, not part of this tree)
        let mut v: Vec<String> = std::fs::read_dir("../corpus").into_iter().flatten().flatten()
            .map(|e| e.path()).filter(|p| p.extension().is_some_and(|x| x == "fwsc"))
            .map(|p| p.to_string_lossy().into_owned()).collect();
        v.sort();
        v
    };
    // ---- encodings from the corpus images
    let mut encs: Vec<Vec<u8>> = vec![];
    let mut seen = std::collections::HashSet::new();
    for p in &pkgs {
        let Ok(pkg) = std::fs::read(p) else { continue };
        let Ok(st) = fm1_soc::stock_from_package(&pkg, None) else { continue };
        let m = fm1_soc::machine::Machine::from_stock(st, &fm1_soc::machine::Options::default());
        let x = &m.soc.xip;
        let mut o = 0usize;
        while o + 8 <= x.len() {
            let win = u64::from_le_bytes(x[o..o + 8].try_into().unwrap());
            match fm1_core::decode_info(win, 0x0200_0000 + o as u32) {
                Some((len, _)) if len > 0 => {
                    let e = x[o..o + len].to_vec();
                    if seen.insert(e.clone()) {
                        encs.push(e);
                    }
                    o += len;
                }
                _ => o += 2,
            }
        }
    }
    eprintln!("{} distinct encodings from {} packages", encs.len(), pkgs.len());
    // ---- the machines: a Soc and a Cpu each, RAM code at CODE
    let mut sa = Soc::new(1 << 20, vec![0; 0x10000]);

    // (M2b) FM1_L0_PERF=1: the engine in perf mode, the flags and the clock not compared (perf
    // mode keeps neither per instruction); FM1_L0_KINDS=a,b: only these kinds (`Raw`, `AddC`, ..)
    let perf = std::env::var("FM1_L0_PERF").map_or(false, |v| v == "1");
    let only: Vec<String> = std::env::var("FM1_L0_KINDS").map_or(vec![], |v| v.split(',').map(String::from).collect());
    let mut session = L0Session { eng: Engine::new(!perf), soc: Soc::new(1 << 20, vec![0; 0x10000]) };
    let (eng, sb) = (&mut *session.eng, &mut session.soc);
    let mut ca = Cpu::new(CODE);
    let mut cb = Cpu::new(CODE);
    ca.jit_on = false;
    cb.jit_on = false;
    // a terminator: an encoding with no micro-op (its block is empty)
    let mut term = None;
    for e in &encs {
        if e.len() != 2 {
            continue;
        }
        write(&mut sa, CODE, e);
        if let Ok(None) = ca.block_at(&mut sa, CODE) {
            term = Some(e.clone());
            break;
        }
    }
    let term = term.expect("an instruction without a micro-op");
    eprintln!("terminator {:02x?}", term);
    // the plain, native-or-escape ops, by kind
    let mut by_kind: HashMap<String, Vec<Vec<u8>>> = HashMap::new();
    let mut slot = CODE;
    let mut placed: Vec<(u32, Vec<u8>, String)> = vec![];
    for e in &encs {
        let mut code = e.clone();
        code.extend_from_slice(&term);
        write(&mut sa, slot, &code);
        write(sb, slot, &code);
        let Ok(Some((_, st, len))) = ca.block_at(&mut sa, slot) else { continue };
        if len != 1 {
            continue;
        }
        let o = ca.bops[st as usize];
        let k = format!("{:?}", o.fast);
        let mut k = k.split([' ', '{', '(']).next().unwrap().to_string();
        if let fm1_core::engine_api::Fast::Raw { route, .. } = o.fast {
            k = format!("Raw{route}");
        }
        if fm1_eng::trans::careful(&o, &ca.swaps) {
            // a pair head: in sequences only (with the next it glues, swaps or runs carefully)
            if !(o.pair_head && !o.fast.may_jump() && !matches!(o.fast, fm1_core::engine_api::Fast::IfBlk { .. })) {
                continue;
            }
            k = format!("{k}#");
        }
        if !only.is_empty() && !only.iter().any(|o| k.trim_end_matches('#') == o) {
            continue;
        }
        let v = by_kind.entry(k.clone()).or_default();
        if v.len() >= 400 {
            continue;
        }
        v.push(e.clone());
        placed.push((slot, e.clone(), k.clone()));
        slot += 16;
        if slot >= DATA.0 - 64 {
            break;
        }
    }
    let mut kinds: Vec<_> = by_kind.iter().map(|(k, v)| (k.clone(), v.len())).collect();
    kinds.sort();
    eprintln!("{} encodings placed, by kind:", placed.len());
    for (k, n) in &kinds {
        eprintln!("  {k} {n}");
    }
    let mut rng = Rng(0x9e37_79b9_7f4a_7c15);
    let (runs, bad) = (std::cell::Cell::new(0u64), std::cell::Cell::new(0u64));
    let mut fails: HashMap<String, u64> = HashMap::new();
    let mut run = |pc: u32, n: u32, label: &str, rng: &mut Rng, sa: &mut Soc, sb: &mut Soc, ca: &mut Cpu, cb: &mut Cpu, eng: &mut Engine| {
        // the same random state on both sides
        let mut data = vec![0u8; (DATA.1 - DATA.0) as usize];
        for c in data.chunks_mut(8) {
            let w = rng.next().to_le_bytes();
            c.copy_from_slice(&w[..c.len()]);
        }
        sa.ram.load(DATA.0 - RAM_BASE, &data);
        sb.ram.load(DATA.0 - RAM_BASE, &data);
        let regs: [u32; 16] = std::array::from_fn(|_| word(rng));
        let (sp, rets, flags) = (DATA.0 + 0x8000 + rng.below(0x40000) & !3, word(rng) & 0x07ff_fffe, rng.below(16));
        for c in [&mut *ca, &mut *cb] {
            c.pc = pc;
            c.regs = regs;
            c.sp = sp;
            c.rets = rets;
            c.flags = flags;
            c.hold_irq = 0;
            c.pred_skips.clear();
            c.pair_pending = None;
        }
        let cyc = sa.periph.cycles;
        sb.periph.cycles = cyc;
        let ia0 = ca.insn_count;
        let ib0 = cb.insn_count;
        let mut alignment_error = None;
        let (ra, rb) = if perf {
            // Run exactly the original requested engine budget. The return is
            // effective work, not the requested limit or the destination PC.
            let rb = eng.run_fast(cb, sb, n);
            let actual = cb.insn_count.checked_sub(ib0);
            let target = rb.as_ref().map(|(k, due)| Observation { count: *k, retired: actual, due: *due });
            let mut last = Ok((0,false));
            let matched = match target {
                Ok(o) => align(n, o, || {
                    let before = ca.insn_count;
                    let step = ca.run_fast(sa, 1);
                    match &step {
                        Ok((k, due)) => { last = Ok((*k,*due)); Ok(Observation {count:*k, retired:ca.insn_count.checked_sub(before), due:*due}) },
                        Err(e) => Err(format!("{e:?}")),
                    }
                }),
                Err(e) => Err(format!("engine error: {e:?}")),
            };
            match matched {
                Ok(o) => {
                    eprintln!("R2_CASE {} {} pc={:#x} requested={} engine={} interp={} engine_due={} interp_due={} result=ALIGNED", runs.get()+1, label, pc, n, o.target, o.executed, o.engine_due, o.interp_due);
                    // Perf deliberately does not compare the event-boundary boolean.
                    // Preserve the actual retired count and compare all remaining snapshot fields.
                    (Ok((o.executed, false)), Ok((o.target, false)))
                }
                Err(msg) => {
                    alignment_error = Some(msg.clone());
                    eprintln!("R2_CASE {} {} pc={:#x} requested={} engine_retired={actual:?} result=UNALIGNED reason={msg}", runs.get()+1, label, pc, n);
                    (last, rb)
                }
            }
        } else { (ca.run_fast(sa, n), eng.run_fast(cb, sb, n)) };
        runs.set(runs.get() + 1);
        let (mut x, mut y) = (Snap::of(ca), Snap::of(cb));
        if perf {
            (x.flags, y.flags) = (0, 0);
            x.insn = x.insn.checked_sub(ia0).unwrap_or(u64::MAX);
            y.insn = y.insn.checked_sub(ib0).unwrap_or(u64::MAX);
        }
        let mut why = String::new();
        if let Some(reason) = alignment_error {
            why = reason;
        } else if format!("{ra:?}") != format!("{rb:?}") {
            why = format!("returns {ra:?} vs {rb:?}");
        } else if x != y {
            why = format!("state\n   interp {x:x?}\n   engine {y:x?}");
        } else if !perf && sa.periph.cycles != sb.periph.cycles {
            why = format!("cycles {} vs {}", sa.periph.cycles, sb.periph.cycles);
        } else {
            let (p, q) = (sa.ram.data.as_slice(), sb.ram.data.as_slice());
            if p != q {
                let i = (0..p.len()).find(|&i| p[i] != q[i]).unwrap();
                why = format!("RAM at {:#x}: {:02x} vs {:02x}", RAM_BASE as usize + i, p[i], q[i]);
            }
        }
        if perf { eprintln!("R2_RESULT {} {} {}",runs.get(),label,if why.is_empty(){"MATCH"}else{"DIFF"}); }
        if !why.is_empty() {
            bad.set(bad.get() + 1);
            let c = fails.entry(label.to_string()).or_insert(0);
            *c += 1;
            if *c <= 2 {
                println!("DIFF {label} at {pc:#x} regs {regs:08x?} sp {sp:#x} rets {rets:#x} flags {flags}: {why}");
            }
            // (put the engine side back in step for the next run)
            let p = sa.ram.data.to_vec();
            sb.ram.load(0, &p);
        }
    };
    for (pc, _, k) in &placed {
        if k.ends_with('#') {
            continue;
        }
        for _ in 0..trials {
            run(*pc, 1, k, &mut rng, &mut sa, sb, &mut ca, &mut cb, eng);
        }
    }
    eprintln!("singles: {} runs, {} differing", runs.get(), bad.get());
    // ---- sequences of non-jumping encodings
    let seqs: Vec<&(u32, Vec<u8>, String)> = placed.iter().filter(|p| {
        let mut c = p.1.clone();
        c.extend_from_slice(&term);
        !["Goto", "Call", "Rts", "CallR", "GotoR", "BrI", "BrR", "BrIEq", "BrINe", "BitBr", "DecBr", "PopPc", "PopRet", "PopMask", "IfBlk", "Tb", "Rti"].contains(&p.2.as_str())
    }).collect();
    let base = DATA.1 + 0x100;
    let (r0, b0) = (runs.get(), bad.get());
    for _ in 0..nseq {
        let k = 2 + rng.below(5) as usize;
        let mut code = vec![];
        let mut names = vec![];
        for _ in 0..k {
            let p = seqs[rng.below(seqs.len() as u32) as usize];
            code.extend_from_slice(&p.1);
            names.push(p.2.clone());
        }
        code.extend_from_slice(&term);
        write(&mut sa, base, &code);
        write(sb, base, &code);
        // (a pair head may glue to the next: one block either way)
        let label = format!("seq {}", names.join("+"));
        run(base, k as u32, &label, &mut rng, &mut sa, sb, &mut ca, &mut cb, eng);
    }
    eprintln!("sequences: {} runs, {} differing", runs.get() - r0, bad.get() - b0);
    let mut f: Vec<_> = fails.into_iter().collect();
    f.sort_by(|a, b| b.1.cmp(&a.1));
    println!("L0: {} runs, {} differing; kinds with differences: {:?}", runs.get(), bad.get(), &f[..f.len().min(30)]);
    println!("engine: {} blocks, io {} esc {} faults {}", eng.stats.translated, eng.stats.io_calls, eng.stats.esc_calls, eng.stats.faults);
    drop(session); // explicit normal teardown; Drop also covers unwinding
    if bad.get() != 0 { std::process::exit(1); }
}

fn write(s: &mut Soc, at: u32, bytes: &[u8]) {
    for (i, b) in bytes.iter().enumerate() {
        s.write8(at + i as u32, *b);
    }
}
