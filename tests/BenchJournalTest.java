package org.fm1.flowlab;
import java.io.*;
import java.util.*;
import java.util.zip.*;
import java.nio.file.*;
public class BenchJournalTest {
 static int pass;
 static void ok(boolean b,String m){if(!b)throw new AssertionError(m);pass++;System.out.println("PASS "+m);}
 public static void main(String[] args)throws Exception{
  File d=Files.createTempDirectory("flow-bench-test").toFile();
  BenchJournal.Config c=new BenchJournal.Config(30,5,120,25,3,45,9);
  ok(c.matrix().size()==18,"18 compatible pairs at >=9 CPUs");
  ok(new BenchJournal.Config(5,0,0,10,3,45,1).matrix().size()==6,"single core restricted");
  ok(c.targetBlocks()==5625,"duration as exact target frames");
  for(int[] pair:c.matrix())ok(pair[1]<=pair[0]&&pair[1]<=8,"compatible pair "+pair[0]+"/"+pair[1]);
  BenchJournal j=new BenchJournal(d,c,Collections.singletonMap("model","TEST <&>"));
  int a=j.begin();ok(a==0&&j.next()==0,"start attempt before DSP");
  long[] s=new long[19];s[0]=940;s[18]=60;s[4]=-1;s[10]=16;
  j.progress(s,1,2,35,36,0.2f);
  BenchJournal r=new BenchJournal(j.file);
  ok(r.get(0,"blocks").equals("940")&&r.get(0,"xruns").equals("-1"),"checkpoint recovered with N/D sentinel");
  r.recover();ok(r.state().equals("PAUSED")&&r.next()==0&&r.get(0,"status").equals("PARTIAL"),"process death preserves attempt and cursor");
  r.begin();r.end("COMPLETE","TARGET_REACHED",0,true);ok(r.next()==1&&r.attempts()==2,"retry retains original");
  r.begin();r.end("ERROR","DSP",3,true);ok(r.next()==2&&r.get(2,"status").equals("ERROR"),"errors retained and advance");
  r.begin();r.progress(s,1,3,35,45,0.8f);r.end("PARTIAL","THERMAL",0,true);ok(r.next()==3&&r.get(3,"reason").equals("THERMAL"),"thermal partial retained");
  r.pause("COOLING_TIMEOUT");ok(r.state().equals("PAUSED")&&r.next()==3,"cool timeout pause");
  ok(BenchJournal.thermalBlocked(3,30,c)&&BenchJournal.thermalBlocked(-1,46,c)&&!BenchJournal.thermalBlocked(-1,Float.NaN,c),"thermal guard and unknown");
  ok(BenchJournal.overloaded(s,c),"late window overload");
  s[18]=2;ok(!BenchJournal.overloaded(s,c),"normal late window");
  BenchJournal.OverloadMonitor mon=new BenchJournal.OverloadMonitor();s[0]=376;s[18]=60;
  ok(!mon.observe(s,c)&&!mon.observe(s,c),"same window not counted twice");s[0]=564;ok(!mon.observe(s,c),"second overload window");s[0]=752;ok(mon.observe(s,c),"third distinct window stops");
  s[0]=940;s[18]=0;ok(!mon.observe(s,c),"good window clears overload");
  ok(BenchJournal.decision(s,c,3,35,false,0).equals("THERMAL"),"thermal priority");
  ok(BenchJournal.decision(s,c,-1,Float.NaN,false,0).equals("THERMAL_SENSOR_LOST"),"sensor failure pauses");
  s[0]=c.targetBlocks();ok(BenchJournal.decision(s,c,1,35,false,0).equals("TARGET_REACHED"),"target reached");
  s[0]=1;ok(BenchJournal.decision(s,c,1,35,false,120000).equals("WALL_TIMEOUT"),"wall watchdog");
  ok(BenchJournal.decision(s,c,1,35,true,5000).equals("OVERLOAD"),"overload termination");
  byte[] before=Files.readAllBytes(r.file.toPath());File obstacle=new File(r.file.getParentFile(),r.file.getName()+".tmp");ok(obstacle.mkdir(),"inject failed write");
  try{r.pause("FAIL");throw new AssertionError("expected IOException");}catch(IOException expected){}
  ok(Arrays.equals(before,Files.readAllBytes(r.file.toPath())),"atomic failure retains original");obstacle.delete();r=new BenchJournal(r.file);
  for(int i=r.next();i<r.size();i++){r.begin();r.end("COMPLETE","TARGET_REACHED",0,true);}
  ok(r.finished()&&r.state().equals("COMPLETE")&&new BenchJournal(r.file).finished(),"full matrix durable");
  ByteArrayOutputStream o=new ByteArrayOutputStream();BenchJournal.export(d,o);Set<String> names=new HashSet<>();String json="";
  try(ZipInputStream z=new ZipInputStream(new ByteArrayInputStream(o.toByteArray()))){for(ZipEntry e;(e=z.getNextEntry())!=null;){names.add(e.getName());byte[] b=z.readAllBytes();if(e.getName().equals("results.json"))json=new String(b,java.nio.charset.StandardCharsets.UTF_8);}}
  ok(names.containsAll(Arrays.asList("results.csv","results.json","report.html","devices.json","journal/"+r.file.getName())),"single self-contained ZIP");
  ok(json.contains("PROCESS_INTERRUPTED")&&json.contains("THERMAL")&&json.contains("ERROR"),"export preserves partial and error");
  ok(r.csv().split("\n").length==r.attempts()+1,"CSV includes all attempts");
  ok(BenchJournal.history(d).size()==1,"persistent history");
  System.out.println("TOTAL "+pass);
 }
}
