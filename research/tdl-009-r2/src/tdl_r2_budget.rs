//! Instruction-budget comparator. Never compare states at different retirement counts.
#[derive(Clone,Copy,Debug)]
pub struct Observation { pub count:u32, pub retired:Option<u64>, pub due:bool }
#[derive(Debug)]
pub struct Match { pub target:u32, pub executed:u32, pub engine_due:bool, pub interp_due:bool }
const MAX_EFFECTIVE:u32=64; // diagnostic ceiling; larger work is explicitly inconclusive
pub fn align(request:u32, engine:Observation, mut step:impl FnMut()->Result<Observation,String>)->Result<Match,String>{
    let target=engine.count;
    if request==0 || request>MAX_EFFECTIVE || target==0 || target>MAX_EFFECTIVE {return Err(format!("budget out of diagnostic scope: requested={request} effective={target}"));}
    if engine.retired!=Some(u64::from(target)){return Err(format!("engine reported {target}, retired {:?}",engine.retired));}
    let(mut executed,mut interp_due)=(0u32,false);
    while executed<target {
        let o=step()?;
        if o.count!=1 || o.retired!=Some(1) {return Err(format!("interpreter single-step mismatch: count={} retired={:?}",o.count,o.retired));}
        executed+=1; interp_due=o.due;
        // Cannot advance across a pending event without servicing it. L0 does not service events.
        if o.due && executed<target {return Err(format!("interpreter event boundary at {executed}/{target}"));}
    }
    Ok(Match{target,executed,engine_due:engine.due,interp_due})
}
#[cfg(test)] mod tests {
    use super::*;
    fn o(c:u32,d:bool)->Observation{Observation{count:c,retired:Some(c.into()),due:d}}
    #[test] fn exact(){for n in 1..=64 {let mut steps=0;let a=align(1,o(n,false),||{steps+=1;Ok(o(1,false))}).unwrap();assert_eq!((a.target,a.executed,steps),(n,n,n));}}
    #[test] fn no_work_is_not_pass(){assert!(align(1,o(0,false),||panic!()).is_err());}
    #[test] fn cap(){assert!(align(1,o(65,false),||panic!()).is_err());}
    #[test] fn engine_count_disagrees(){assert!(align(1,Observation{retired:Some(2),..o(1,false)},||panic!()).is_err());}
    #[test] fn interp_count_disagrees(){assert!(align(1,o(1,false),||Ok(Observation{retired:Some(0),..o(1,false)})).is_err());}
    #[test] fn zero_progress(){assert!(align(1,o(4,false),||Ok(o(0,false))).is_err());}
    #[test] fn overshoot(){assert!(align(1,o(1,false),||Ok(o(2,false))).is_err());}
    #[test] fn stop_error(){assert!(align(1,o(2,false),||Err("decode error".into())).is_err());}
    #[test] fn due_before_target(){assert!(align(1,o(2,true),||Ok(o(1,true))).is_err());}
    #[test] fn terminal_due_recorded(){let a=align(1,o(1,true),||Ok(o(1,false))).unwrap();assert!(a.engine_due&&!a.interp_due);}
    #[test] fn short_budget_preserved(){let a=align(6,o(2,false),||Ok(o(1,false))).unwrap();assert_eq!(a.executed,2);}
}
