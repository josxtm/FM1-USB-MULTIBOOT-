// Final counters and bounded checksums, without exporting a framebuffer or PCM.
fn observe(soc: &fm1_soc::Soc) {
    fn checksum(words: impl Iterator<Item = u16>) -> u32 {
        words.fold(0, |sum, word| sum.rotate_left(5) ^ word as u32)
    }
    println!(
        "OBS lcd_frames={} revision={} rgb565={:08x} audio_samples={} halves={} pcm16={:08x}",
        soc.lcd.frames, soc.lcd.revision, checksum(soc.lcd.fb.iter().copied()),
        soc.periph.audio.len(), soc.periph.audio_halves,
        checksum(soc.periph.audio.iter().map(|&x| x as u16))
    );
}
