package org.fm1.flowlab;
import java.io.*;import java.nio.file.*;import java.util.*;
public class BenchFocusTest{
 static int n;
 static void ok(boolean b,String m){if(!b)throw new AssertionError(m);n++;System.out.println("PASS "+m);}
 public static void main(String[] args)throws Exception{
  BenchJournal.Config c=new BenchJournal.Config(60,0,180,25,3,45,8,true,false,4);
  List<int[]> p=c.matrix();ok(p.size()==5,"default focus 4 optimized pairs plus 16/2 affinity");
  ok(p.get(0)[0]==8&&p.get(0)[1]==1&&p.get(0)[2]==1,"8/1 first candidate");
  ok(p.get(4)[0]==16&&p.get(4)[1]==2&&p.get(4)[2]==2,"16/2 affinity isolated");
  BenchJournal.Config ab=new BenchJournal.Config(60,0,180,25,3,45,8,true,true,3);
  ok(ab.matrix().size()==12,"A/B with optional 16/4 and 32/2");
  BenchJournal.Config one=new BenchJournal.Config(60,0,180,25,3,45,1,true,true,4);
  ok(one.matrix().size()==2,"CPU constrained focus");
  File d=Files.createTempDirectory("focus-test").toFile();Map<String,String> device=new HashMap<>();device.put("model","T");device.put("processors","8");device.put("fmx_sha256","pin");device.put("aot_sha256","aot");BenchJournal j=new BenchJournal(d,c,device);
  j.begin();long[] s=new long[BenchJournal.METRICS.length];Arrays.fill(s,-1);s[0]=11250;s[1]=0;s[3]=11250*3000L;s[4]=0;s[5]=0;s[6]=0;s[9]=1;s[16]=4500;s[19]=1;s[20]=0;s[21]=1;s[35]=11250;
  j.progress(s,0,0,24,25,0.2f);j.end("COMPLETE","TARGET_REACHED",0,true);ok(j.get(0,"rt_assessment").equals("TARGET_CLEAN"),"clean classification with measured counters");
  j.begin();s[9]=2;s[3]=11250*2500L;s[16]=4400;s[20]=1;s[21]=2;s[37]=4;s[50]=2100;
  j.progress(s,0,0,24,25,0.2f);j.end("COMPLETE","TARGET_REACHED",0,true);
  ok(j.get(1,"profile_config").equals("1")&&j.get(1,"lane0_tracks").equals("4"),"profile and lane persisted");
  ok(BenchJournal.recommendWorkers(d,8,1,8,device)==2,"adaptive chooses qualified faster prior candidate");
  BenchJournal another=new BenchJournal(d,c,device);another.begin();s[9]=1;s[20]=0;s[21]=1;s[3]=11250*1700L;s[16]=3500;another.progress(s,0,0,24,25,0.2f);another.end("COMPLETE","TARGET_REACHED",0,true);
  ok(BenchJournal.recommendWorkers(d,8,1,8,device)==1,"later faster serial candidate wins on new session");
  Map<String,String> different=new HashMap<>(device);different.put("model","other");
  ok(BenchJournal.recommendWorkers(d,8,1,8,different)==2,"fallback candidate, not cross-device history");
  j.begin();s[5]=1;s[6]=64;j.progress(s,0,0,24,25,0.2f);j.end("COMPLETE","TARGET_REACHED",0,true);
  ok(j.get(2,"rt_assessment").equals("TARGET_DEGRADED"),"complete with gaps not clean");
  j.begin();s[4]=-1;s[5]=0;s[6]=0;j.progress(s,0,0,24,25,0.2f);j.end("COMPLETE","TARGET_REACHED",0,true);
  ok(j.get(3,"rt_assessment").equals("TARGET_NOT_MEASURED"),"N/D not zero");
  BenchJournal r=new BenchJournal(j.file);
  ok(r.cfg.focus&&r.cfg.profileSelection==4&&r.next()==4,"focus resume durable");
  ok(r.csv().contains("lane0_render_mean_us")&&r.csv().contains("profile_effective"),"compatible expanded CSV");
  System.out.println("TOTAL "+n);
 }
}
