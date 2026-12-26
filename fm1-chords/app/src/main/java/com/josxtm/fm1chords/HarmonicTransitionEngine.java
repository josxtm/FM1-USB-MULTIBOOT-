package com.josxtm.fm1chords;

import java.util.Arrays;
import java.util.Random;
import java.util.concurrent.CancellationException;

final class HarmonicTransitionEngine {
  enum Profile {
    HARMONIC("Armónico"),
    CHROMATIC("Cromático"),
    DIATONIC("Diatónico"),
    MODAL("Modal"),
    JAZZ("Jazz"),
    AMBIENT("Ambient"),
    TENSION("Tensión progresiva");
    final String label;

    Profile(String label) {
      this.label = label;
    }

    @Override
    public String toString() {
      return label;
    }
  }

  static final int AUTO = -1, WIDTH = 10;
  private static final Chord[] bank = new Chord[204];
  private static final int[] masks = new int[204], tension = new int[204];
  private static final int[] major = {0, 2, 4, 5, 7, 9, 11},
      minor = {0, 2, 3, 5, 7, 8, 10},
      dorian = {0, 2, 3, 5, 7, 9, 10},
      lydian = {0, 2, 4, 6, 7, 9, 11};

  static {
    for (int i = 0; i < bank.length; i++) {
      Chord c = bank[i] = new Chord(i / 17, i % 17);
      for (int v = 0; v < c.voices(); v++) {
        masks[i] |= 1 << (c.pitch(v) % 12);
        for (int w = 0; w < v; w++) {
          int d = distance(c.pitch(w), c.pitch(v));
          tension[i] += d == 6 ? 4 : d == 1 ? 3 : d == 2 ? 1 : 0;
        }
      }
    }
  }

  private static int id(Chord c) {
    return c.root * 17 + c.type;
  }

  private static int distance(int a, int b) {
    int d = Math.abs(a - b) % 12;
    return Math.min(d, 12 - d);
  }

  private static int scale(int root, int[] offsets) {
    int mask = 0;
    for (int n : offsets) mask |= 1 << ((n + root) % 12);
    return mask;
  }

  private static boolean minorThird(int i) {
    return (masks[i] & (1 << ((bank[i].root + 3) % 12))) != 0;
  }

  private static boolean dominant(int i) {
    return bank[i].type == 8 || bank[i].type == 15;
  }

  private static int common(int a, int b) {
    return Integer.bitCount(masks[a] & masks[b]);
  }

  private static int outside(int i, int key) {
    return Integer.bitCount(masks[i] & ~key);
  }

  private static int motion(int a, int b) {
    int sum = 0;
    for (int i = 0; i < bank[a].voices(); i++) {
      int min = 6;
      for (int j = 0; j < bank[b].voices(); j++)
        min = Math.min(min, distance(bank[a].pitch(i), bank[b].pitch(j)));
      sum += min;
    }
    return sum;
  }

  private static double edge(
      int a, int b, Profile profile, int key, int modalColor, double progress, boolean last) {
    int d = distance(bank[a].root, bank[b].root), shared = common(a, b);
    int step = (bank[b].root - bank[a].root + 12) % 12;
    int type = bank[b].type;
    boolean resolves = step == 5 && dominant(a);
    double score = shared * 2 - motion(a, b) - motion(b, a) - d * .35 + (resolves ? 9 : 0);
    if (d == 0 && profile != Profile.AMBIENT) score -= 10;
    if (masks[a] == masks[b]) score -= 32;
    if (!last) score -= outside(b, key) * 2;
    switch (profile) {
      case HARMONIC:
        // Predominant to V, then a stronger cadence into the selected tonic.
        int cadence = resolves ? (last ? 40 : 19) : step == 5 ? 7 : 0;
        int preparation = dominant(b) && (step == 2 || step == 5 || step == 11) ? 10 : 0;
        if (dominant(a) && !resolves) preparation -= 14;
        if (type == 0 || type == 1) preparation += 3;
        return score
            + cadence
            + preparation
            - (last ? 0 : outside(b, key) * 4 + (bank[b].voices() - 3) * 6);
      case CHROMATIC:
        return score + (d == 1 ? 32 : -d * 5) + (type == 12 ? 3 : 0);
      case DIATONIC:
        return score
            + (step == 5 ? 6 : 0)
            - (last ? 0 : outside(b, key) * 40 + 2 * (bank[b].voices() - 3));
      case MODAL:
        int color = modalColor;
        return score
            + (last ? 0 : ((masks[b] & color) != 0 ? 10 : 0) - outside(b, key) * 26)
            + (d == 2 ? 6 : 0)
            - (dominant(a) ? 10 : 0);
      case JAZZ:
        return score
            + (step == 5 ? 16 : 0)
            + (resolves ? (last ? 24 : 9) : 0)
            + (type == 10 || type == 14 || type == 11 ? 7 : 0)
            + (dominant(b) && minorThird(a) && step == 5 ? 10 : 0)
            + 4 * (bank[b].voices() - 3);
      case AMBIENT:
        return score
            + 4 * shared
            - 2 * d
            + (type == 4 || type == 5 || type == 13 || type == 16 ? 11 : 0)
            - tension[b] * 2;
      default:
        return score
            + (last
                ? (resolves ? 12 : 0) + tension[a]
                : -5 * Math.abs(tension[b] - progress * 9)
                    - 4 * Math.max(0, tension[a] - tension[b]));
    }
  }

  private static final class Path {
    final int[] ids;
    final double score;

    Path(int[] ids, double score) {
      this.ids = ids;
      this.score = score;
    }
  }

  Chord[] generate(Chord start, Chord end, int count, Profile profile, long seed, Chord[] avoid) {
    if (count < AUTO || count > 16) throw new IllegalArgumentException("intermedios");
    int first = id(start), last = id(end);
    if (count == AUTO)
      count =
          Math.min(
              6,
              1
                  + distance(start.root, end.root) / 2
                  + (common(first, last) == 0 ? 1 : 0)
                  + (profile == Profile.TENSION || profile == Profile.JAZZ ? 1 : 0));
    int modalColor = 0;
    int key = scale(end.root, minorThird(last) ? minor : major);
    if (profile == Profile.MODAL) {
      key = scale(start.root, minorThird(first) ? dorian : lydian);
      modalColor = 1 << ((start.root + (minorThird(first) ? 9 : 6)) % 12);
    }
    Random rng = new Random(seed);
    Path[] beam = {new Path(new int[] {first}, 0)};
    for (int k = 1; k <= count; k++) {
      if (Thread.currentThread().isInterrupted()) throw new CancellationException();
      Path[] next = new Path[WIDTH];
      for (Path path : beam) {
        int a = path.ids[k - 1];
        for (int b = 0; b < bank.length; b++) {
          if (b == a || b == last || b == first) continue;
          double value =
              path.score
                  + edge(a, b, profile, key, modalColor, k / (double) count, false)
                  + rng.nextDouble() * 4;
          for (int i = 0; i < k; i++)
            if (masks[path.ids[i]] == masks[b]) value -= i >= k - 3 ? 32 : 8;
          if (k == count) {
            value += edge(b, last, profile, key, modalColor, 1, true);
            if (avoid != null && avoid.length == count + 2 && id(avoid[k]) == b) {
              boolean same = true;
              for (int i = 1; i < k; i++) if (id(avoid[i]) != path.ids[i]) same = false;
              if (same) continue;
            }
          } else value += common(b, last) * .45;
          int pos = WIDTH;
          while (pos > 0 && (next[pos - 1] == null || value > next[pos - 1].score)) pos--;
          if (pos == WIDTH) continue;
          System.arraycopy(next, pos, next, pos + 1, WIDTH - pos - 1);
          int[] seq = Arrays.copyOf(path.ids, k + 1);
          seq[k] = b;
          next[pos] = new Path(seq, value);
        }
      }
      beam = next;
    }
    // Re-rank complete paths by actual register-aware voice motion.
    double best = Double.NEGATIVE_INFINITY;
    Chord[] result = null;
    for (Path path : beam) {
      Chord[] seq = new Chord[count + 2];
      seq[0] = start;
      seq[count + 1] = end;
      for (int i = 1; i <= count; i++) seq[i] = bank[path.ids[i]];
      double score = path.score;
      int[] prev = new int[VoiceLeadingEngine.LIMIT];
      for (Chord c : seq) {
        int[] voices = VoiceLeadingEngine.next(prev, c);
        for (int v = 0; v < voices.length; v++)
          if (prev[v] * voices[v] != 0) score -= .22 * Math.abs(prev[v] - voices[v]);
        prev = voices;
      }
      if (score > best) {
        best = score;
        result = seq;
      }
    }
    return result;
  }
}
