package org.fm1.flowlab;
import java.nio.file.*;
import java.util.Arrays;

// Linux JVM: same JNI descriptors, C shim and Rust renderer as in Android.
public final class Lab {
  static {
    System.loadLibrary("flow");
  }
  private static native long openSynth(byte[] data);
  private static native void closeSynth(long h);
  private static native int event(long h, int type, int id, float v);
  private static native int render(long h, float[] pcm);
  public static void main(String[] args) throws Exception {
    byte[] raw = Files.readAllBytes(Paths.get(args[0]));
    if (openSynth(new byte[8]) != 0)
      throw new AssertionError("invalid input");
    for (int voices : new int[] {1, 4, 8, 16}) {
      long h = openSynth(raw);
      if (h == 0)
        throw new AssertionError("open");
      try {
        if (render(h, new float[10]) != -1)
          throw new AssertionError("invalid buffer");
        StreamMidi midi = new StreamMidi((type, k, v) -> {
          if (event(h, type, k, v) != 0)
            throw new AssertionError("MIDI");
        });
        float[] pcm = new float[512];
        long[] ns = new long[1000];
        int late = 0;
        float peak = 0;
        for (int i = 0; i < voices; i++)
          midi.feed(new byte[] {(byte) 144, (byte) (48 + i), 100}, 0, 3);
        for (int i = -32; i < ns.length; i++) {
          long start = System.nanoTime();
          if (render(h, pcm) != 256)
            throw new AssertionError("render");
          long elapsed = System.nanoTime() - start;
          if (i >= 0) {
            ns[i] = elapsed;
            if (elapsed > 5333333)
              late++;
            for (float v : pcm) peak = Math.max(peak, Math.abs(v));
          }
        }
        if (!(peak > 0 && peak <= 1))
          throw new AssertionError("peak");
        for (int i = 0; i < voices; i++)
          midi.feed(new byte[] {(byte) 144, (byte) (48 + i), 0}, 0, 3);
        if (event(h, 0, 10, 1400) != 0 || render(h, pcm) != 256)
          throw new AssertionError("automation");
        Arrays.sort(ns);
        System.out.printf("JNI x86_64 frames=256 voices=%d peak=%f p50_ns=%d p99_ns=%d max_ns=%d "
                          + "over_budget=%d%n",
            voices, peak, ns[499], ns[989], ns[999], late);
      } finally {
        closeSynth(h);
      }
    }
  }
}
