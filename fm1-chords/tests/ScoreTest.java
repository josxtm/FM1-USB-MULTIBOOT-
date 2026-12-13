import com.josxtm.fm1chords.Score;
public class ScoreTest {
 public static void main(String[] args) {
  int[] frames={0,172,277,382,487,607,727,832,967};
  if(Score.NAMES.length!=9 || Score.NOTES.length!=9)throw new AssertionError("9 stages");
  for(int i=0;i<9;i++){
   if(Score.START[i]!=frames[i]/30.0 || Score.stage(Score.START[i])!=i)throw new AssertionError("stage "+i);
   if(i>0 && Score.stage((frames[i]-1)/30.0)!=i-1)throw new AssertionError("preceding frame");
   if(Score.NOTES[i].length!=8)throw new AssertionError("voices");
   for(int v=0;v<8;v++){
    if(Score.pitch(v,Score.START[i])!=Score.NOTES[i][v])throw new AssertionError("pitch");
    if(Score.NOTES[i][v]<28||Score.NOTES[i][v]>72)throw new AssertionError("keyboard range");
   }
  }
  for(int i=1;i<5;i++)if(Score.NOTES[i][6]!=70-i)throw new AssertionError("chromatic");
  if(Score.NOTES[1][7]!=72 || Score.NOTES[5][2]!=48 || Score.NOTES[6][2]!=47)throw new AssertionError("reference octave geometry");
  if(Score.clamp(-1)!=0 || Score.clamp(99)!=Score.END || Score.wrap(Score.END)!=0)throw new AssertionError("transport");
  for(int i=0;i<8;i++)for(double t=0;t<Score.END;t+=1.0/60){double x=Score.pitch(i,t);if(!Double.isFinite(x)||x<28||x>72)throw new AssertionError("continuous pitch");}
  System.out.println("Score H01 assertions PASS");
 }
}
