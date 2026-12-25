package com.josxtm.fm1chords;

public final class ChordTest {
 public static void main(String[] args){
  int[][] expected={{0,4,7},{0,3,7},{0,3,6},{0,4,8},{0,2,7},{0,5,7},{0,4,7,9},{0,3,7,9},{0,4,7,10},{0,4,7,11},{0,3,7,10},{0,3,6,10},{0,3,6,9},{0,4,7,14},{0,3,7,10,14},{0,4,7,10,14},{0,4,7,11,14}};
  int count=0;
  for(int r=0;r<12;r++)for(int t=0;t<expected.length;t++){
   Chord c=new Chord(r,t);
   check(c.voices()==expected[t].length);
   for(int v=0;v<c.voices();v++){
    int pitch=c.pitch(v);
    check(pitch==36+r+expected[t][v]&&pitch>=28&&pitch<=72);
    String s=c.note(v);
    int pc=new int[]{0,2,4,5,7,9,11}["CDEFGAB".indexOf(s.charAt(0))];
    for(int i=1;i<s.length();i++)pc+=s.charAt(i)=='♯'?1:-1;
    check(Math.floorMod(pc,12)==pitch%12);
   }
   count++;
  }
  check(new Chord(1,0).notes().equals("C♯ · E♯ · G♯"));
  check(new Chord(0,12).notes().equals("C · E♭ · G♭ · B♭♭"));
  check(new Chord(9,1).name().equals("Am"));
  System.out.println("ChordTest PASS: "+count+" chords");
 }
 static void check(boolean b){if(!b)throw new AssertionError();}
}
