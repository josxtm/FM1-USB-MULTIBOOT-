(module
 (memory (export "memory") 2)
 (func (export "getAbiVersion") (result i32) i32.const 1)
 (func (export "getNumParams") (result i32) i32.const 1)
 (func (export "init") (param f32))
 (global $keys (mut i32) (i32.const 0))
 (func (export "noteOn") (param i32 i32)
 global.get $keys i32.const 1 local.get 0 i32.shl i32.or global.set $keys)
 (func (export "noteOff") (param i32)
 global.get $keys i32.const 1 local.get 0 i32.shl i32.const -1 i32.xor i32.and global.set $keys)
 (func (export "process") (param i32 i32 i32 i32 i32)
 (local $v f32)
 global.get $keys i32.popcnt f32.convert_i32_u i32.const 65536 f32.load f32.mul local.set $v
 (loop $fill
 local.get 2 local.get $v f32.store
 local.get 3 local.get $v f32.store
 local.get 2 i32.const 4 i32.add local.set 2
 local.get 3 i32.const 4 i32.add local.set 3
 local.get 4 i32.const 1 i32.sub local.tee 4 br_if $fill)))
