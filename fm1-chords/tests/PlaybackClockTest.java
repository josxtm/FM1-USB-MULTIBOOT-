import com.josxtm.fm1chords.PlaybackClock;
public class PlaybackClockTest {
 static int checks;
 static void eq(long a,long b){checks++;if(a!=b)throw new AssertionError(a+" != "+b);}
 public static void main(String[] args){
  PlaybackClock c=new PlaybackClock(22050,789390);
  c.start(0,0);eq(c.frame(0),0);eq(c.frame(22050),22050);eq(c.frame(22050),22050);
  c.start(441000,22050);eq(c.frame(22050),441000);eq(c.frame(44100),463050);
  c.start(0,44100);eq(c.frame(44100),0);eq(c.frame(66150),22050);
  c.start(100,-10);eq(c.frame(-5),105);eq(c.frame(5),115);
  c.start(789380,200);eq(c.frame(209),789389);eq(c.frame(215),789390);eq(c.frame(300),789390);
  c.start(-30,300);eq(c.frame(300),0);c.start(999999,300);eq(c.frame(300),789390);
  c.start(1000,300);eq(c.frame(400),1100);c.start(1100,400);eq(c.frame(500),1200);
  System.out.println("PlaybackClock assertions PASS: "+checks);
 }
}
