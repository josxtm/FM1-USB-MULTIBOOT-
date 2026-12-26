package com.josxtm.fm1chords;

import java.util.concurrent.CancellationException;

/** One beat per event. Only the Canvas samples curves between events. */
final class Timeline {
  static final int RATE = 22050;
  final Chord[] chords;
  final int[][] voices;
  final int[] frames;
  final int length;

  Timeline(Chord[] sequence, int bpm) {
    if (bpm < 40 || bpm > 200) throw new IllegalArgumentException("BPM");
    chords = sequence.clone();
    voices = new int[chords.length][];
    frames = new int[chords.length + 1];
    int[] prev = new int[VoiceLeadingEngine.LIMIT];
    for (int i = 0; i < chords.length; i++) {
      voices[i] = prev = VoiceLeadingEngine.next(prev, chords[i]);
      frames[i + 1] = (int) Math.round((i + 1) * 60.0 * RATE / bpm);
    }
    length = frames[chords.length];
  }

  int stage(int frame) {
    int i = 0;
    while (i + 1 < chords.length && frame >= frames[i + 1]) i++;
    return i;
  }

  short[] render() {
    short[] pcm = new short[length];
    for (int i = 0; i < chords.length; i++) {
      int n = frames[i + 1] - frames[i];
      double[] step = new double[voices[i].length];
      int active = 0;
      for (int v = 0; v < step.length; v++)
        if (voices[i][v] != 0) {
          step[v] = 2 * Math.PI * 440 * Math.pow(2, (voices[i][v] - 69) / 12.0) / RATE;
          active++;
        }
      for (int k = 0; k < n; k++) {
        if ((k & 1023) == 0 && Thread.currentThread().isInterrupted())
          throw new CancellationException();
        double sum = 0;
        for (double s : step) if (s != 0) sum += Math.sin(k * s) + .12 * Math.sin(2 * k * s);
        double env = Math.min(1, Math.min(k / 220.0, (n - 1 - k) / 660.0));
        pcm[frames[i] + k] = (short) (sum * env * 9000 / active);
      }
    }
    return pcm;
  }
}
