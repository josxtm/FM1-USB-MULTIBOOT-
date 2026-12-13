package com.josxtm.fm1chords;

/** Original reconstruction of a line-cliche exercise; pitches/timing inferred, not extracted MIDI. */
public final class Score {
 public static final String[] NAMES={"Unison","Am","Am(maj7)","Am7","Am6","Fmaj7","E7sus4","E7","Am9"};
 public static final String[] MOVING={"A","A","G♯","G","F♯","F","E","G♯","A"};
 public static final double[] START={0,4.7,9.3,12.5,15.8,20.0,23.5,27.0,32.0};
 public static final double END=36.1;
 // Eight individually identified voices, low to high. Voicings are candidate originals.
 public static final int[][] NOTES={
  {57,57,57,57,57,57,57,57},
  {33,45,52,57,60,64,69,76},
  {33,45,52,57,60,64,68,76},
  {33,45,52,57,60,64,67,76},
  {33,45,52,57,60,64,66,76},
  {29,41,52,57,60,64,65,76},
  {28,40,52,57,59,64,74,76},
  {28,40,52,56,59,64,74,76},
  {33,45,52,57,60,64,71,79}
 };
 public static int stage(double t){int i=0;while(i+1<START.length && t>=START[i+1])i++;return i;}
 public static double pitch(int voice,double t){
  int i=stage(t);
  if(i+1==START.length)return NOTES[i][voice];
  double a=START[i+1]-.65, u=Math.max(0,Math.min(1,(t-a)/.65));
  u=u*u*(3-2*u);
  return NOTES[i][voice]+(NOTES[i+1][voice]-NOTES[i][voice])*u;
 }
 public static double clamp(double t){return Math.max(0,Math.min(END,t));}
 private Score(){}
}
