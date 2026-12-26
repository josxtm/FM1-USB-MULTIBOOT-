package com.josxtm.fm1chords;

import com.josxtm.fm1chords.HarmonicTransitionEngine.Profile;
import java.util.*;

public class TransitionTest {
  static void check(boolean ok) {
    if (!ok) throw new AssertionError();
  }

  static String names(Chord[] seq) {
    StringBuilder s = new StringBuilder();
    for (Chord c : seq) s.append(c.name()).append(" ");
    return s.toString();
  }

  static int mask(Chord c) {
    int value = 0;
    for (int v = 0; v < c.voices(); v++) value |= 1 << (c.pitch(v) % 12);
    return value;
  }

  static void verify(Timeline t, Chord a, Chord b, int count) {
    check(t.chords[0] == a && t.chords[t.chords.length - 1] == b);
    check(
        (count < 0 || t.chords.length == count + 2)
            && t.chords.length >= 2
            && t.chords.length <= 18);
    for (int i = 0; i < t.chords.length; i++) {
      check(t.stage(t.frames[i]) == i && t.stage(t.frames[i + 1] - 1) == i);
      int actual = 0;
      for (int v = 0; v < 5; v++) {
        int n = t.voices[i][v];
        if (n == 0) continue;
        check(n >= 36 && n <= 72);
        actual |= 1 << (n % 12);
        for (int w = 0; w < v; w++) {
          int m = t.voices[i][w];
          check(m != n);
          if (i > 0 && m != 0 && t.voices[i - 1][w] * t.voices[i - 1][v] != 0)
            check((n - m) * (t.voices[i - 1][v] - t.voices[i - 1][w]) > 0);
        }
      }
      check(actual == mask(t.chords[i]));
    }
  }

  static int dissonance(Chord c) {
    int sum = 0;
    for (int i = 0; i < c.voices(); i++)
      for (int j = 0; j < i; j++) {
        int interval = (c.pitch(i) - c.pitch(j)) % 12;
        if (interval == 6 || interval == 1 || interval == 11) sum += 3;
        if (interval == 2 || interval == 10) sum++;
      }
    return sum;
  }

  public static void main(String[] args) {
    long start = System.nanoTime();
    HarmonicTransitionEngine engine = new HarmonicTransitionEngine();
    Chord c = new Chord(0, 0), am = new Chord(9, 1);
    for (int i = 0; i < 204; i++) {
      Chord a = new Chord(i / 17, i % 17), b = new Chord(11 - i / 17, 16 - i % 17);
      for (int k = 0; k < 204; k++) {
        Chord target = new Chord(k / 17, k % 17);
        Chord[] direct = engine.generate(a, target, 0, Profile.HARMONIC, 5, null);
        verify(new Timeline(direct, 120), a, target, 0);
      }
      verify(new Timeline(engine.generate(a, b, 1, Profile.HARMONIC, i, null), 120), a, b, 1);
    }
    System.out.println("Direct pairs PASS 41616");
    int[] major = VoiceLeadingEngine.next(new int[5], c),
        minor = VoiceLeadingEngine.next(major, am);
    int held = 0, low = 128;
    for (int i = 0; i < 5; i++)
      if (minor[i] != 0) {
        if (major[i] == minor[i]) held++;
        low = Math.min(low, minor[i]);
      }
    check(held == 2 && low % 12 != 9);
    Chord ninth = new Chord(6, 14);
    Timeline max = new Timeline(new Chord[] {c, ninth, c, c}, 40);
    verify(max, c, c, 2);
    int[] doubled =
        VoiceLeadingEngine.next(VoiceLeadingEngine.next(new int[5], new Chord(4, 14)), c);
    check(Arrays.stream(doubled).filter(n -> n > 0 && n % 12 == 0).count() == 2);
    for (int n = 0; n < 4; n++)
      System.out.println(
          "Manual " + n + " " + names(engine.generate(c, am, n, Profile.HARMONIC, 5, null)));
    Set<String> profiles = new HashSet<>();
    for (Profile p : Profile.values()) {
      for (int n = -1; n <= 16; n++) {
        Chord[] path = engine.generate(c, am, n, p, 5, null);
        verify(new Timeline(path, 137), c, am, n);
        if (n == 3) {
          profiles.add(names(path));
          switch (p) {
            case HARMONIC:
              check(path[3].root == 4 && path[3].type == 8);
              break;
            case CHROMATIC:
              for (int i = 1; i <= 3; i++)
                check(
                    Math.abs(path[i].root - path[i - 1].root) % 12 == 1
                        || Math.abs(path[i].root - path[i - 1].root) == 11);
              break;
            case DIATONIC:
              for (Chord chord : path) check((mask(chord) & ~0xab5) == 0);
              break;
            case MODAL:
              check(((mask(path[1]) | mask(path[2]) | mask(path[3])) & 64) != 0);
              break;
            case JAZZ:
              for (int i = 1; i <= 3; i++) check(path[i].voices() >= 4);
              break;
            case AMBIENT:
              for (int i = 1; i <= 3; i++)
                check(Integer.bitCount(mask(path[i]) & mask(path[i - 1])) >= 3);
              break;
            case TENSION:
              check(
                  dissonance(path[1]) < dissonance(path[2])
                      && dissonance(path[2]) < dissonance(path[3])
                      && dissonance(path[3]) > dissonance(am));
              break;
          }
          System.out.println(p + " " + names(path));
        }
        if (n != 0) {
          Chord[] other = engine.generate(c, am, n, p, 6, path);
          check(!names(path).equals(names(other)));
          verify(new Timeline(other, 200), c, am, n);
        }
      }
    }
    check(profiles.size() == 7);
    Chord maj7 = new Chord(0, 9);
    Chord[] auto = engine.generate(maj7, ninth, -1, Profile.HARMONIC, 42, null);
    verify(new Timeline(auto, 80), maj7, ninth, -1);
    System.out.println("AUTO " + names(auto));
    check(names(auto).equals(names(engine.generate(maj7, ninth, -1, Profile.HARMONIC, 42, null))));
    Set<String> seeds = new HashSet<>();
    for (int s = 0; s < 12; s++) seeds.add(names(engine.generate(c, am, 4, Profile.JAZZ, s, null)));
    check(seeds.size() > 1);
    for (int bpm : new int[] {40, 137, 200}) {
      Timeline t = new Timeline(engine.generate(c, c, 16, Profile.TENSION, 12, null), bpm);
      verify(t, c, c, 16);
      short[] pcm = t.render();
      check(pcm.length == Math.round(18 * 60.0 * Timeline.RATE / bpm));
      for (int i = 0; i < 18; i++) {
        check(pcm[t.frames[i]] == 0 && pcm[t.frames[i + 1] - 1] == 0);
        boolean audible = false;
        for (int f = t.frames[i]; f < t.frames[i + 1]; f++) audible |= Math.abs(pcm[f]) > 500;
        check(audible);
      }
      System.out.println(bpm + " BPM " + pcm.length * 2 + " bytes");
    }
    System.out.println("TransitionTest PASS " + (System.nanoTime() - start) / 1000000 + " ms");
  }
}
