package com.josxtm.fm1chords;

/** Original reconstruction of a line-cliche exercise; frame-measured label boundaries, pitches inferred from marker/key geometry; not source MIDI. */
public final class Score {
 public static final String[] NAMES={"Unison","Am","Am(maj7)","Am7","Am6","Fmaj7","E7sus4","E7","Am9"};
 public static final String[] MOVING={"A","A","G♯","G","F♯","F","E","G♯","A"};
 public static final double[] START={0,172/30.0,277/30.0,382/30.0,487/30.0,607/30.0,727/30.0,832/30.0,967/30.0};
 public static final double END=1074/30.0;
 // Eight individually identified voices, low to high. Voicings are candidate originals.
 public static final int[][] NOTES={
  {57,57,57,57,57,57,57,57},
  {33,45,52,57,60,64,69,72},
  {33,45,52,57,60,64,68,72},
  {33,45,52,57,60,64,67,72},
  {33,45,52,57,60,64,66,72},
  {29,41,48,57,60,64,65,72},
  {28,40,47,57,59,62,64,71},
  {28,40,47,56,59,62,64,71},
  {33,45,52,55,59,60,64,71}
 };
 public static int stage(double t){int i=0;while(i+1<START.length && t>=START[i+1])i++;return i;}
 public static double pitch(int voice,double t){
  int i=stage(t);
  if(i+1==START.length)return NOTES[i][voice];
  double a=START[i+1]-.65, u=Math.max(0,Math.min(1,(t-a)/.65));
  u=u*u*(3-2*u);
  return NOTES[i][voice]+(NOTES[i+1][voice]-NOTES[i][voice])*u;
 }
 public static double wrap(double t){return ((t%END)+END)%END;}
 public static double clamp(double t){return Math.max(0,Math.min(END,t));}
 private Score(){}
}
