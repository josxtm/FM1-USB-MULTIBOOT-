//! Synthetic lifecycle probe; no firmware or physical device. Execute only after the same isolation preflight as L0.
use fm1_core::{Bus,Cpu};
use fm1_eng::engine::Engine;
use fm1_soc::Soc;
struct Session { eng:Box<Engine>, soc:Soc }
impl Drop for Session { fn drop(&mut self){ self.eng.release(&mut self.soc); } }
const CODE:u32=0x01c00400;
const MARK:u32=0x01c80000;
fn fd_count()->Option<usize>{std::fs::read_dir("/proc/self/fd").ok().map(|d|d.count())}
fn cycle(i:u32) {
 let mut s=Session{eng:Engine::new(true),soc:Soc::new(1<<20,vec![0;0x10000])};
 let old=s.soc.ram.data.as_ptr();let old_code=s.soc.ram.code.as_ptr();
 s.soc.write8(CODE,0);s.soc.write8(CODE+1,2); // known empty-block terminator, R1 corpus log
 s.soc.write32(MARK,i^0x5a55a55a);
 let mut cpu=Cpu::new(CODE);cpu.jit_on=false;
 let r=s.eng.run_fast(&mut cpu,&mut s.soc,1);
 assert_eq!(r.as_ref().map(|x|x.0).ok(),Some(0),"terminator must not retire");
 assert_ne!(s.soc.ram.data.as_ptr(),old,"expected remapping; fallback not a pass");
 s.soc.write32(MARK,i^0x12345678);
 s.eng.release(&mut s.soc);
 assert_eq!(s.soc.ram.data.as_ptr(),old);assert_eq!(s.soc.ram.code.as_ptr(),old_code);
 assert_eq!(s.soc.read32(MARK),i^0x12345678);
 s.eng.release(&mut s.soc); // idempotent on released memory, before Drop calls release again
}
fn main(){cycle(0);let before=fd_count();for i in 1..=32{cycle(i);}let after=fd_count();assert_eq!(before,after,"file descriptor count changed");println!("RELEASE_PROBE cycles=33 restored=33 fd_before={before:?} fd_after={after:?}");}
