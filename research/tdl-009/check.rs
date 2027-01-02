// MIT. Separate offline consumer of the original M-Flasher formats and model tables.
#![allow(dead_code)]
#[path="m-flasher/src/formats.rs"] mod formats;
#[path="m-flasher/src/boards.rs"] mod boards;
#[path="m-flasher/src/firmware.rs"] mod firmware;
fn main(){
    for id in [0x856014,0xb36014,0xeb6014,0xffffff] {
        let models:Vec<_>=boards::BOARDS.iter().filter(|b|b.flash_id==id||b.other_flash.contains(&id)).map(|b|b.name).collect();
        println!("{} matched {:?}",boards::flash_text(id),models);
        assert_eq!(models.len(),match id {0xb36014=>2,0xffffff=>0,_=>1});
        assert_eq!(boards::flash_tested(id),id!=0xffffff);
    }
    for file in std::env::args().skip(1){
        let data=std::fs::read(&file).unwrap();
        let package=formats::Package::parse(&data).expect("FWSC");
        println!("{} {} {} {}",file,package.identity,package.flash.len(),package.files.len());
        for (_, crc, contents) in package.files.values(){
            assert_eq!(formats::crc16(contents),*crc);
        }
    }
}
