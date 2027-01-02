// MIT. In-memory function comparison only. No audio output or persisted flash image.
use fm1_eng::{harness::machine, run::EngMachine};
use fm1_soc::Action;
fn main() -> Result<(),String>{
    let file=std::env::args().nth(1).unwrap();
    let pkg=std::fs::read(file).map_err(|e|e.to_string())?;
    let make=|| {
        let mut m=machine(&pkg,false,0)?;
        for (ms,a) in [(400,Action::Key{id:21,down:true}), (530,Action::Key{id:21,down:false}),
            (610,Action::Enc{enc:0,clicks:2}),(680,Action::Enc{enc:0,clicks:-2})] {
            let at=m.soc.periph.cycle_of_ms(ms);
            m.soc.periph.script.push_back((at,a));
        }
        Ok::<_,String>(m)
    };
    let mut x=make()?;
    let mut y=EngMachine::new(make()?,false);
    let mut previous=None;
    let mut observed=false;
    for t in [300,450,560,655,800] {
        while x.soc.periph.ms()<t { x.run(20000)?; x.soc.periph.audio.clear(); }
        while y.m.soc.periph.ms()<t { y.run(20000)?; y.m.soc.periph.audio.clear(); }
        let (a,b)=(&x.soc,&y.m.soc);
        let same=a.lcd.fb==b.lcd.fb;
        let change=previous.as_ref().is_some_and(|p|p!=&a.lcd.fb);
        previous=Some(a.lcd.fb.clone());
        observed |= change;
        println!("t={t} ms={}/{} lcd_equal={same} revisions={}/{} change={} resets={}/{} pending={}/{} dma={}/{}",
          a.periph.ms(),b.periph.ms(),a.lcd.revision,b.lcd.revision,change,a.resets,b.resets,
          a.periph.script.len(),b.periph.script.len(),a.periph.audio_halves,b.periph.audio_halves);
    }
    println!("blank={} lcd_change_observed={} flash_delta_equal={} changed_sectors={}/{}",
      x.soc.lcd.revision==0,observed,x.changed_sectors()==y.m.changed_sectors(),x.changed_sectors().len(),y.m.changed_sectors().len());
    Ok(())
}
