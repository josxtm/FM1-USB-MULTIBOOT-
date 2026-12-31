package org.fm1.flowlab;
public class MidiCheck {
  public static void main(String[] args) {
    StringBuilder log = new StringBuilder();
    StreamMidi s = new StreamMidi((type, k, v) -> log.append(type + "/" + k + "/" + v + " "));
    byte[] b = {(byte) 0x91, 60, (byte) 248, 99, 62, 0, (byte) 0xb2, 20, 127, (byte) 240, 1, 2,
        (byte) 247, 3, 4, (byte) 0x8f, 61, 1};
    for (int i = 0; i < b.length; i++) s.feed(b, i, 1);
    if (!"144/60/99 128/62/0 176/20/127 128/61/1 ".equals(log.toString()))
      throw new AssertionError(log);
    System.out.println(
        "MIDI fragments, running status, real-time clock, CC, SysEx skip, release PASS " + log);
  }
}
