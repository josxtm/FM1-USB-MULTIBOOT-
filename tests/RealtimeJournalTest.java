package org.fm1.flowlab;
import java.io.*;import java.nio.*;import java.nio.file.*;import java.util.*;import java.util.zip.*;
public class RealtimeJournalTest{
 static int n;static void ok(boolean b,String s){if(!b)throw new AssertionError(s);System.out.println("PASS "+s);n++;}
 public static void main(String[] args)throws Exception{
  BenchJournal.Config c=new BenchJournal.Config(245,30,180,25,3,40,8,true,true,4,true,true,false,false);
  List<int[]> a=c.matrix();ok(a.size()==5,"five focused arms, not historical matrix");
  ok(a.get(1)[3]==0&&a.get(2)[3]==1&&a.get(3)[4]==1&&a.get(4)[0]==32,"reference/candidate/stress/score distinct");
  BenchJournal.Config no32=new BenchJournal.Config(245,30,180,25,3,40,8,true,false,4,true,true,true,true);ok(no32.matrix().size()==6,"optional pin and no-trace A/B");
  File dir=Files.createTempDirectory("flow6-journal").toFile();BenchJournal j=new BenchJournal(dir,c,Collections.emptyMap());int attempt=j.begin();
  byte[] bytes=new byte[(10+48*2)*4];ByteBuffer q=ByteBuffer.wrap(bytes).order(ByteOrder.LITTLE_ENDIAN);for(int x:new int[]{0x36434c46,1,1,48,2,100,0,64,32,64})q.putInt(x);
  TraceFiles.Receipt r=TraceFiles.save(j.file,attempt,1,bytes);ok(r.count==2&&r.seen==100&&r.sha.length()==64,"trace header/hash durable");
  try{TraceFiles.save(j.file,attempt,1,bytes);throw new AssertionError("overwrite");}catch(IOException ex){ok(true,"trace originals immutable");}
  try{TraceFiles.save(j.file,attempt,2,bytes);throw new AssertionError("wrong kind");}catch(IOException ex){ok(true,"trace validation fail closed");}
  j.noteTrace(attempt,r,null,"PARTIAL_TRACE");long[] s=new long[BenchJournal.METRICS.length];Arrays.fill(s,-1);s[0]=100;s[5]=1;s[213]=1;j.progress(s,0,0,24,24,0);j.end("PARTIAL","USER_STOP",0,false);
  BenchJournal recovered=new BenchJournal(j.file);ok(recovered.cfg.realtimeCampaign&&recovered.next()==0&&recovered.get(0,"producer_trace_sha256").equals(r.sha),"STOP and resume retain trace receipt");
  ByteArrayOutputStream o=new ByteArrayOutputStream();BenchJournal.export(dir,o);Set<String> names=new HashSet<>();try(ZipInputStream z=new ZipInputStream(new ByteArrayInputStream(o.toByteArray()))){for(ZipEntry e;(e=z.getNextEntry())!=null;){names.add(e.getName());byte[] v=z.readAllBytes();if(e.getName().endsWith(r.name))ok(Arrays.equals(bytes,v),"ZIP trace byte exact");}}
  ok(names.containsAll(Arrays.asList("results.csv","results.json","report.html","devices.json","trace-format.json","trace_index.csv","trace/"+r.name)),"complete export");
  System.out.println("TOTAL "+n);
 }
}
