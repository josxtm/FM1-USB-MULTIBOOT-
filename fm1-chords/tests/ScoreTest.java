import com.josxtm.fm1chords.Score;
public class ScoreTest {
 public static void main(String[] args) {
  if(Score.NAMES.length!=9 || Score.NOTES.length!=9)throw new AssertionError("9 stages");
  for(int i=0;i<9;i++){
   if(Score.stage(Score.START[i])!=i)throw new AssertionError("stage "+i);
   if(Score.NOTES[i].length!=8)throw new AssertionError("voices");
   for(int v=0;v<8;v++)if(Score.pitch(v,Score.START[i])!=Score.NOTES[i][v])throw new AssertionError("pitch");
  }
  for(int i=1;i<5;i++)if(Score.NOTES[i][6]!=70-i)throw new AssertionError("chromatic");
  if(Score.clamp(-1)!=0 || Score.clamp(99)!=Score.END)throw new AssertionError("clamp");
  System.out.println("Score assertions PASS");
 }
}
