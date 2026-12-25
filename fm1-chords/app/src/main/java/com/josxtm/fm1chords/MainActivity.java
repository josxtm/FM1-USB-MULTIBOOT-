package com.josxtm.fm1chords;

import android.app.Activity;
import android.app.AlertDialog;
import android.widget.*;
import android.os.Bundle;
import android.os.SystemClock;
import android.graphics.*;
import android.view.*;
import android.media.*;

public final class MainActivity extends Activity {
 private Flow view;
 @Override public void onCreate(Bundle b){
  super.onCreate(b);
  getWindow().getDecorView().setSystemUiVisibility(5894);
  view=new Flow();setContentView(view);
 }
 @Override protected void onResume(){super.onResume();if(view!=null)view.foreground=true;}
 @Override protected void onPause(){super.onPause();if(view!=null){view.foreground=false;view.pause();}}
 @Override protected void onDestroy(){if(view!=null)view.close();super.onDestroy();}
 private final class Flow extends View {
  private final Paint p=new Paint(3);
  private final int[] colors={0xff75caff,0xff819cff,0xffd986ff,0xffff7295,0xffffae63,0xffffd859,0xff66e9d8,0xff79dcff};
  private final Path path=new Path();
  private long anchor=SystemClock.elapsedRealtime();
  private double offset=0;
  private boolean playing=false, ready=false, destroyed=false, foreground=true;
  private AudioTrack audio;
  private static final int RATE=22050;
  private Chord chord;
  private int generation;
  private PlaybackClock clock;
  private double end(){return chord==null?Score.END:Chord.END;}
  private double clamp(double t){return Math.max(0,Math.min(end(),t));}
  private double pitch(int v,double t){return chord==null?Score.pitch(v,t):chord.pitch(v);}
  private int voices(){return chord==null?8:chord.voices();}
  private int stages(){return chord==null?Score.START.length:1;}
  private String name(int st){return chord==null?Score.NAMES[st]:chord.name();}
  private void selectChord(){
   final LinearLayout layout=new LinearLayout(MainActivity.this);
   layout.setOrientation(LinearLayout.VERTICAL);
   int pad=(int)(20*getResources().getDisplayMetrics().density);
   layout.setPadding(pad,pad/2,pad,pad/2);
   TextView rootLabel=new TextView(MainActivity.this);rootLabel.setText("Nota fundamental");layout.addView(rootLabel);
   Spinner root=new Spinner(MainActivity.this);ArrayAdapter<String> roots=new ArrayAdapter<>(MainActivity.this,android.R.layout.simple_spinner_dropdown_item,Chord.ROOTS);root.setAdapter(roots);root.setSelection(chord==null?9:chord.root);layout.addView(root);
   TextView typeLabel=new TextView(MainActivity.this);typeLabel.setText("Tipo de acorde");layout.addView(typeLabel);
   Spinner type=new Spinner(MainActivity.this);ArrayAdapter<String> types=new ArrayAdapter<>(MainActivity.this,android.R.layout.simple_spinner_dropdown_item,Chord.TYPES);type.setAdapter(types);type.setSelection(chord==null?0:chord.type);layout.addView(type);
   new AlertDialog.Builder(MainActivity.this).setTitle("Elegir acorde").setView(layout)
     .setPositiveButton("Escuchar",(d,w)->load(new Chord(root.getSelectedItemPosition(),type.getSelectedItemPosition())))
     .setNeutralButton("Demostración",(d,w)->load(null)).setNegativeButton("Cancelar",null).show();
  }
  Flow(){super(MainActivity.this);setLayerType(View.LAYER_TYPE_SOFTWARE,null);setKeepScreenOn(true);setContentDescription("FM1 CHORDS. Pulsa Acordes arriba a la derecha para elegir; toca la animación para reproducir o pausar.");
   load(null);
  }
  private void load(Chord selected){
   pause();if(audio!=null){audio.release();audio=null;}
   chord=selected;offset=0;ready=false;
   final int token=++generation;
   final double duration=end();
   final int frames=(int)Math.round(duration*RATE);
   clock=new PlaybackClock(RATE,frames);
   invalidate();
   new Thread(()->{
    short[] pcm=renderAudio(selected,duration,frames);
    AudioTrack a=null;
    try{
     a=new AudioTrack(AudioManager.STREAM_MUSIC,RATE,AudioFormat.CHANNEL_OUT_MONO,AudioFormat.ENCODING_PCM_16BIT,pcm.length*2,AudioTrack.MODE_STATIC);
     // MODE_STATIC becomes initialized only after PCM is written.
     if(a.getState()==AudioTrack.STATE_UNINITIALIZED || a.write(pcm,0,pcm.length)!=pcm.length
       || a.getState()!=AudioTrack.STATE_INITIALIZED){a.release();a=null;}
    }catch(RuntimeException ex){if(a!=null)a.release();a=null;}
    final AudioTrack result=a;
    runOnUiThread(()->{if(destroyed||token!=generation){if(result!=null)result.release();return;}audio=result;ready=true;if(foreground)resumeAt(0);invalidate();});
   },"chords-pcm").start();
  }
  private short[] renderAudio(Chord selected,double duration,int n){
   int voices=selected==null?8:selected.voices();
   short[] out=new short[n];double[] phase=new double[voices];
   for(int k=0;k<n;k++){
    double t=k/(double)RATE, sum=0;
    for(int v=0;v<voices;v++){
     double f=440*Math.pow(2,((selected==null?Score.pitch(v,t):selected.pitch(v))-69)/12);
     phase[v]+=2*Math.PI*f/RATE;
     sum+=Math.sin(phase[v])+.12*Math.sin(phase[v]*2);
    }
    double env=Math.min(1,Math.min(t/.08,(duration-t)/.18));
    out[k]=(short)(sum/voices*9000*Math.max(0,env));
   }return out;
  }
  private double time(){if(!playing)return offset;if(audio!=null)return clamp(clock.seconds(audio.getPlaybackHeadPosition()));return clamp(offset+(SystemClock.elapsedRealtime()-anchor)/1000.0);}
  void pause(){if(audio!=null)try{audio.pause();}catch(IllegalStateException ignored){}offset=time();playing=false;invalidate();}
  void resumeAt(double t){
   offset=clamp(t);if(offset>=end())offset=0;
   if(audio!=null)try{audio.pause();int frame=(int)Math.round(offset*RATE);if(audio.setPlaybackHeadPosition(frame)!=AudioTrack.SUCCESS)throw new IllegalStateException("seek failed");clock.start(frame,audio.getPlaybackHeadPosition());audio.play();}catch(IllegalStateException ex){audio.release();audio=null;}
   anchor=SystemClock.elapsedRealtime();playing=true;invalidate();
  }
  void close(){destroyed=true;playing=false;if(audio!=null){audio.release();audio=null;}}
  private float y(double pitch){return (float)(217-(pitch-57)*4.55);}
  private float x(double t,double now){return 138+(float)((t-now)*55);}
  private void line(Canvas c,float x1,float y1,float x2,float y2,int color,float width){p.setColor(color);p.setStrokeWidth(width);p.setStyle(Paint.Style.STROKE);c.drawLine(x1,y1,x2,y2,p);p.setStyle(Paint.Style.FILL);}
  private void text(Canvas c,String s,float x,float y,float size,int color,boolean bold){p.setColor(color);p.setTypeface(bold?Typeface.create("sans-serif",Typeface.BOLD):Typeface.create("sans-serif",Typeface.NORMAL));p.setTextAlign(Paint.Align.CENTER);p.setTextSize(size);c.drawText(s,x,y,p);}
  private boolean black(int n){int pc=n%12;return pc==1||pc==3||pc==6||pc==8||pc==10;}
  private void rect(Canvas c,float l,float t,float r,float b,int col,float rad){p.setColor(col);c.drawRoundRect(l,t,r,b,rad,rad,p);}
  private void keyboard(Canvas c,double now){
   int[] active=new int[128];for(int i=0;i<voices();i++)active[(int)Math.round(pitch(i,now))]=colors[i];
   float step=343f/27;int white=0;
   for(int n=28;n<=72;n++){if(black(n))continue;float xx=19+white++*step;int col=active[n];if(col!=0)p.setShadowLayer(5,0,0,col);rect(c,xx,389,xx+step-1,441,col==0?0xff191e2a:col,1.8f);p.clearShadowLayer();}
   white=0;for(int n=28;n<=72;n++){if(!black(n)){white++;continue;}float xx=19+white*step-step*.32f;int col=active[n];if(col!=0)p.setShadowLayer(5,0,0,col);rect(c,xx,389,xx+step*.64f,421,col==0?0xff070a11:col,1.8f);p.clearShadowLayer();}
  }
  @Override protected void onDraw(Canvas c){
   super.onDraw(c);double now=time();if(playing&&now>=end()){pause();resumeAt(0);now=0;}
   c.drawColor(0xff090b12);float sc=Math.min(getWidth()/384f,getHeight()/525f);c.save();c.translate((getWidth()-384*sc)/2,(getHeight()-525*sc)/2);c.scale(sc,sc);
   p.setShader(new RadialGradient(150,255,310,new int[]{0xff202438,0xff0a0d15},null,Shader.TileMode.CLAMP));c.drawRect(0,0,384,525,p);p.setShader(null);
   int st=chord==null?Score.stage(now):0;
   text(c,"F M 1   C H O R D S",116,23,10,0xffa4adc1,false);
   rect(c,251,5,372,35,0xff263c48,6);text(c,"ACORDES ▾",311,24,12,0xff7ee8d7,true);
   text(c,name(st),192,70,34,0xfff0f3ff,true);
   text(c,chord!=null?chord.notes():st==0?"Nota inicial":st==7?"E  ·  G♯  ·  B  ·  D":st==8?"A  ·  E  ·  G  ·  B  ·  C":"Voz móvil: "+Score.MOVING[st],192,91,11,0xffa4adc1,false);
   c.save();c.clipRect(0,102,384,375);
   for(int n=28;n<=72;n+=2)line(c,0,y(n),384,y(n),0x102e527c,.7f);
   for(int i=0;i<stages();i++){float xx=x(chord==null?Score.START[i]:0,now);if(xx>=-20&&xx<=400){line(c,xx,126,xx,374,0x35485870,.8f);text(c,name(i),xx,117,9,0xffa5adc1,false);}}
   line(c,138,126,138,374,0x886b7895,.9f);
   for(int v=0;v<voices();v++){
    path.reset();double start=Math.max(0,now-138/55.0);path.moveTo(x(start,now),y(pitch(v,start)));
    for(double t=start+.035;t<now;t+=.035)path.lineTo(x(t,now),y(pitch(v,t)));
    path.lineTo(138,y(pitch(v,now)));p.setStyle(Paint.Style.STROKE);p.setStrokeWidth(1.7f);p.setColor(colors[v]);p.setShadowLayer(4,0,0,colors[v]);c.drawPath(path,p);p.clearShadowLayer();
    path.reset();path.moveTo(138,y(pitch(v,now)));for(double t=now+.04;t<=Math.min(end(),now+5.2);t+=.04)path.lineTo(x(t,now),y(pitch(v,t)));
    p.setColor((colors[v]&0x00ffffff)|0x33000000);p.setStrokeWidth(.8f);c.drawPath(path,p);p.setStyle(Paint.Style.FILL);
    p.setColor(colors[v]);p.setShadowLayer(7,0,0,colors[v]);c.drawCircle(138,y(pitch(v,now)),4.6f,p);p.clearShadowLayer();p.setColor(0xffeefaff);c.drawCircle(138,y(pitch(v,now)),1.9f,p);
   }
   c.restore();keyboard(c,now);line(c,19,456,362,456,0xff32394e,1);line(c,19,456,19+(float)(343*now/end()),456,0xff7ee8d7,1.4f);
   text(c,""+(st+1)+" / "+stages(),344,469,9,0xff9ca7be,false);
   text(c,chord!=null?Chord.TYPES[chord.type]:st<2?"Una nota se abre en un acorde":st<5?"Descenso cromático de una voz":st<8?"Tensión y resolución":"Regreso a La menor",192,485,13,0xfff2f4ff,true);
   text(c,!ready?"Preparando audio…":audio==null?(playing?"Ⅱ  PAUSA · SIN AUDIO":"▶  REPRODUCIR · SIN AUDIO"):playing?"Ⅱ  PAUSA":"▶  REPRODUCIR",192,512,10,0xff7ee8d7,true);
   c.restore();if(playing)postInvalidateOnAnimation();
  }
  @Override public boolean onTouchEvent(android.view.MotionEvent e){
   if(e.getAction()!=MotionEvent.ACTION_UP)return true;
   float sc=Math.min(getWidth()/384f,getHeight()/525f), yy=(e.getY()-(getHeight()-525*sc)/2)/sc, xx=(e.getX()-(getWidth()-384*sc)/2)/sc;
   if(xx>=251&&xx<=372&&yy>=5&&yy<=35){selectChord();performClick();return true;}
   if(!ready)return true;
   if(yy>=444&&yy<=470){double t=clamp((xx-19)/343*end());boolean was=playing;pause();if(was)resumeAt(t);else{offset=t;invalidate();}}else if(playing)pause();else resumeAt(offset);
   performClick();return true;
  }
  @Override public boolean performClick(){super.performClick();return true;}
 }
}
