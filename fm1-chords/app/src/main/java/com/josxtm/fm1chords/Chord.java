package com.josxtm.fm1chords;

/** Immutable single-chord exercise. Interval and diatonic degree tables are paired. */
final class Chord {
 static final String[] ROOTS={"C","C♯","D","E♭","E","F","F♯","G","A♭","A","B♭","B"};
 static final String[] TYPES={"Mayor","Menor","Disminuido","Aumentado","Sus2","Sus4","Sexta","Menor sexta","Séptima dominante","Mayor séptima","Menor séptima","Semidisminuido","Séptima disminuida","Add9","Menor novena","Novena dominante","Mayor novena"};
 static final String[] SUFFIX={"","m","dim","aug","sus2","sus4","6","m6","7","maj7","m7","m7♭5","dim7","add9","m9","9","maj9"};
 private static final int[][] I={{0,4,7},{0,3,7},{0,3,6},{0,4,8},{0,2,7},{0,5,7},{0,4,7,9},{0,3,7,9},{0,4,7,10},{0,4,7,11},{0,3,7,10},{0,3,6,10},{0,3,6,9},{0,4,7,14},{0,3,7,10,14},{0,4,7,10,14},{0,4,7,11,14}};
 private static final int[][] D={{0,2,4},{0,2,4},{0,2,4},{0,2,4},{0,1,4},{0,3,4},{0,2,4,5},{0,2,4,5},{0,2,4,6},{0,2,4,6},{0,2,4,6},{0,2,4,6},{0,2,4,6},{0,2,4,8},{0,2,4,6,8},{0,2,4,6,8},{0,2,4,6,8}};
 private static final String LETTERS="CDEFGAB";
 private static final int[] NATURAL={0,2,4,5,7,9,11};
 static final double END=4;
 final int root,type;
 Chord(int root,int type){
  if(root<0||root>=ROOTS.length||type<0||type>=TYPES.length)throw new IllegalArgumentException("Invalid chord");
  this.root=root;this.type=type;
 }
 String name(){return ROOTS[root]+SUFFIX[type];}
 int voices(){return I[type].length;}
 int pitch(int voice){return 36+root+I[type][voice];}
 String note(int voice){
  int letter=(LETTERS.indexOf(ROOTS[root].charAt(0))+D[type][voice])%7;
  int delta=Math.floorMod(root+I[type][voice]-NATURAL[letter]+6,12)-6;
  String s=String.valueOf(LETTERS.charAt(letter));
  for(int j=0;j<Math.abs(delta);j++)s+=delta>0?"♯":"♭";
  return s;
 }
 String notes(){
  StringBuilder b=new StringBuilder();
  for(int v=0;v<voices();v++){if(v>0)b.append(" · ");b.append(note(v));}
  return b.toString();
 }
}
