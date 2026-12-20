// Laboratory C ABI for the single-threaded, trusted Python driver.
use fm1_core::Bus;
use fm1_soc::{usb::USB_LO as U, Soc, RAM_BASE as R};
use std::cell::Cell;
type Hook = unsafe extern "C" fn(*const u8, *const u8, usize, *mut u8) -> i32;
thread_local! { static HOOK: Cell<Option<Hook>> = const { Cell::new(None) }; }
fn stage(c: &[u8; 31], data: &[u8]) -> Option<[u8; 13]> {
    let hook = HOOK.with(Cell::get)?;
    let mut csw = [0; 13];
    let rc = unsafe { hook(c.as_ptr(), data.as_ptr(), data.len(), csw.as_mut_ptr()) };
    (rc == 0).then_some(csw)
}
fn reg(s: &mut Soc, i: u32, v: u32) {
    s.write32(U + 4, i << 8 | v)
}
fn get(s: &mut Soc, i: u32) -> u32 {
    reg(s, i, 0x4000);
    s.read32(U + 4) & 255
}
fn put(s: &mut Soc, data: &[u8]) {
    for (i, &b) in data.iter().enumerate() {
        s.ram.write8(i as u32, b)
    }
}
fn send(s: &mut Soc, data: &[u8]) -> bool {
    put(s, data);
    s.write32(U + 12, data.len() as u32);
    reg(s, 17, 1);
    get(s, 17) == 0
}
fn receive(s: &mut Soc, n: u32) -> Option<Vec<u8>> {
    reg(s, 20, 32);
    if get(s, 22) != n || get(s, 20) != 1 {
        return None;
    }
    let packet = (0..n).map(|i| s.ram.read8(256 + i)).collect();
    reg(s, 20, 0);
    Some(packet)
}
// mode 0 RO denial, 1 write, 2 unplug, 3 readback, 4 reset, 5 malformed.
fn exercise(image: &[u8], payload: &[u8], mode: u32) -> Option<i32> {
    let mut s = Soc::new(65536, vec![]);
    if mode == 0 || mode == 3 {
        s.attach_host(image.to_vec())
    } else {
        s.attach_f04_lab(image.to_vec(), stage)
    }
    s.write32(U, 37);
    for (i, v) in [(15, 3), (1, 8), (1, 0)] {
        reg(&mut s, i, v)
    }
    s.write32(U + 24, R);
    for setup in [[0, 5, 1, 0, 0, 0, 0, 0], [0, 9, 1, 0, 0, 0, 0, 0]] {
        put(&mut s, &setup);
        s.write32(U + 8, 8);
        reg(&mut s, 17, 10);
        reg(&mut s, 17, 96);
        if get(&mut s, 17) != 1 {
            return None;
        }
        reg(&mut s, 0, 1);
    }
    s.write32(U + 28, R);
    s.write32(U + 40, R + 256);
    reg(&mut s, 14, 1);
    reg(&mut s, 24, 0x21);
    let mut cmd = [0u8; 31];
    cmd[..4].copy_from_slice(b"USBC");
    cmd[4] = 73;
    cmd[9] = 4;
    cmd[14] = 10;
    cmd[15] = 42;
    cmd[17..21].copy_from_slice(&1089u32.to_be_bytes());
    cmd[23] = 2;
    if mode == 3 {
        cmd[12] = 128;
        cmd[15] = 40
    }
    if mode == 5 {
        cmd[23] = 1
    }
    if !send(&mut s, &cmd) {
        return ((mode == 0 && s.ro_violation()) || mode == 5).then_some(1);
    }
    if mode == 0 || mode == 5 {
        return None;
    }
    if mode != 3 {
        for (i, b) in payload.chunks_exact(64).enumerate() {
            if !send(&mut s, b) {
                return None;
            }
            if i == 6 && (mode == 2 || mode == 4) {
                if mode == 2 {
                    s.disconnect_host()
                } else {
                    s.write32(U, 0)
                }
                return (s.read32(U + 4) == 0 && s.delay_host_csw().is_none()).then_some(2);
            }
        }
    }
    reg(&mut s, 14, 2);
    reg(&mut s, 26, 0x21);
    if mode == 3 {
        for b in payload.chunks_exact(64) {
            if receive(&mut s, 64)? != b {
                return None;
            }
        }
    }
    let csw = receive(&mut s, 13)?;
    if csw != b"USBSI\0\0\0\0\0\0\0\0" || !s.host_matches(image) { return None; }
    // Return a negative publication decision after a real post-CSW event.
    if mode == 6 { s.disconnect_host(); return Some(3); }
    if mode == 7 { s.write32(U, 0); return Some(3); }
    if mode == 8 { return Some(3); }
    Some(0)
}
/// Safety: image and payload point to 34603008 and 1024 readable bytes.
/// Callback consumes borrowed buffers synchronously, writing exactly 13 CSW bytes on success.
#[no_mangle]
pub unsafe extern "C" fn exercise_f04(
    image: *const u8,
    payload: *const u8,
    mode: u32,
    hook: Hook,
) -> i32 {
    HOOK.with(|h| h.set(Some(hook)));
    let rc = exercise(
        std::slice::from_raw_parts(image, 34603008),
        std::slice::from_raw_parts(payload, 1024),
        mode,
    )
    .unwrap_or(-1);
    HOOK.with(|h| h.set(None));
    rc
}
