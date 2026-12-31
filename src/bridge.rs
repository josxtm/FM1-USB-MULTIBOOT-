//! Single-owner API shared by the JNI adapter and the offline measurements.
//! Callers must supply valid aligned buffers and use a live handle on one thread.
use crate::{Host, PluginExport};
use std::slice;

#[unsafe(no_mangle)]
unsafe extern "C" fn flow_open(data: *const u8, len: usize) -> *mut Host {
    if data.is_null() || len > 4 * 1024 * 1024 {
        return std::ptr::null_mut();
    }
    let bytes = unsafe { slice::from_raw_parts(data, len) };
    PluginExport::parse(bytes)
        .and_then(|e| e.host())
        .map_or(std::ptr::null_mut(), |h| Box::into_raw(Box::new(h)))
}

#[unsafe(no_mangle)]
unsafe extern "C" fn flow_close(h: *mut Host) {
    if !h.is_null() {
        drop(unsafe { Box::from_raw(h) });
    }
}

#[unsafe(no_mangle)]
unsafe extern "C" fn flow_event(h: *mut Host, kind: i32, index: i32, value: f32) -> i32 {
    let Some(h) = (unsafe { h.as_mut() }) else {
        return -1;
    };
    let res = match kind {
        0 => h.set(index as usize, value),
        0x90 if (0..128).contains(&index)
            && value.fract() == 0.
            && (1.0..=127.0).contains(&value) =>
        {
            h.on(index as u8, value as u8)
        }
        0x80 | 0x90 if (0..128).contains(&index) && (kind == 0x80 || value == 0.) => {
            h.off(index as u8)
        }
        _ => return -1,
    };
    if res.is_ok() { 0 } else { -1 }
}

#[unsafe(no_mangle)]
unsafe extern "C" fn flow_render(h: *mut Host, out: *mut f32, frames: usize) -> i32 {
    if out.is_null() || !(1..=1024).contains(&frames) {
        return -1;
    }
    let Some(h) = (unsafe { h.as_mut() }) else {
        return -1;
    };
    let buf = unsafe { slice::from_raw_parts_mut(out, frames * 2) };
    h.render_interleaved(buf).map_or(-1, |n| n as i32)
}

// Copy the original 30 defaults once at rack setup. Caller owns 30 floats.
#[unsafe(no_mangle)]
unsafe extern "C" fn flow_defaults(data: *const u8, len: usize, out: *mut f32) -> i32 {
    if data.is_null() || out.is_null() || len > 4 * 1024 * 1024 {
        return -1;
    }
    let Ok(export) = PluginExport::parse(unsafe { slice::from_raw_parts(data, len) }) else {
        return -1;
    };
    if export.params.len() != 30 {
        return -1;
    }
    let dest = unsafe { slice::from_raw_parts_mut(out, 30) };
    for (x, p) in dest.iter_mut().zip(&export.params) {
        *x = p.default;
    }
    0
}
