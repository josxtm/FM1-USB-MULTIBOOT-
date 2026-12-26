package com.josxtm.fm1chords;

import java.util.Arrays;

/** Index = persistent voice ID. Zero is a rest, outside the playable range. */
final class VoiceLeadingEngine {
  static final int LIMIT = 5;
  private final int[] notes = new int[LIMIT], order = new int[LIMIT], ids = new int[LIMIT];
  private final int[] prev, best = new int[LIMIT];
  private final Chord chord;
  private int count, size, minimum = Integer.MAX_VALUE;

  static int[] next(int[] previous, Chord target) {
    return new VoiceLeadingEngine(previous, target).best;
  }

  private VoiceLeadingEngine(int[] previous, Chord target) {
    prev = previous;
    chord = target;
    for (int pitch = 36; pitch <= 72; pitch++)
      for (int id = 0; id < LIMIT; id++) if (prev[id] == pitch) order[count++] = id;
    size = target.voices();
    enumerate(0, 36, 0);
    // A doubled root can retain a voice when the harmony contracts.
    if (count > size) {
      size++;
      enumerate(0, 36, 0);
    }
  }

  // Enumerate inversions and open/closed registers. Require every chord degree.
  private void enumerate(int pos, int low, int mask) {
    if (pos == size) {
      if (mask != (1 << chord.voices()) - 1) return;
      int cost =
          Math.abs(notes[0] - 46)
              + Math.abs(notes[size - 1] - 62)
              + Math.abs(count - size) * 8
              + (size - chord.voices()) * 6;
      for (int i = 1; i < size; i++) cost += 3 * Math.max(0, notes[i] - notes[i - 1] - 12);
      if (count == 0 && notes[0] % 12 != chord.root) cost += 12;
      assign(0, 0, Math.min(count, size), cost);
      return;
    }
    for (int degree = 0; degree < chord.voices(); degree++) {
      int bit = 1 << degree;
      if ((mask & bit) != 0 && (degree != 0 || size == chord.voices())) continue;
      for (int n = low + (chord.pitch(degree) - low + 48) % 12; n <= 72; n += 12) {
        notes[pos] = n;
        enumerate(pos + 1, n + 1, mask | bit);
      }
    }
  }

  // All monotone injections of the smaller set. Gaps may occur at any position.
  private void assign(int i, int old, int remaining, int cost) {
    if (cost >= minimum) return;
    if (i == size) {
      minimum = cost;
      Arrays.fill(best, 0);
      for (int k = 0; k < size; k++) if (ids[k] >= 0) best[ids[k]] = notes[k];
      for (int k = 0; k < size; k++)
        if (ids[k] < 0) {
          int id = 0;
          while (best[id] != 0) id++;
          best[id] = notes[k];
        }
      return;
    }
    if (remaining > 0)
      for (int j = old; j <= count - remaining; j++) {
        ids[i] = order[j];
        int d = Math.abs(notes[i] - prev[ids[i]]);
        assign(i + 1, j + 1, remaining - 1, cost + (d == 0 ? 0 : 4 + d * 2 + d * d));
      }
    if (size - i > remaining) {
      ids[i] = -1;
      assign(i + 1, old, remaining, cost);
    }
  }
}
