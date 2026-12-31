package org.fm1.flowlab;
import java.io.*;import java.nio.file.*;import java.util.*;import java.util.zip.*;
public class FinalCampaignTest{
 static int n;
 static void ok(boolean b,String m){if(!b)throw new AssertionError(m);n++;System.out.println("PASS "+m);}
 static long[] clean(int policy,int workload){
  long[] s=new long[BenchJournal.METRICS.length];Arrays.fill(s,-1);
  s[0]=45940;s[1]=0;s[3]=45940*3100L;s[4]=0;s[5]=0;s[6]=0;s[7]=480;s[8]=1;s[9]=2;s[16]=4700;s[19]=1;s[20]=1;s[213]=policy;s[214]=workload;s[217]=1;s[218]=0;s[220]=1;s[221]=0;return s;
 }
 public static void main(String[] args)throws Exception{
  BenchJournal.Config c=new BenchJournal.Config(245,30,180,25,3,40,8,true,false,4,true,true,false,false,true,false);
  List<int[]> a=c.matrix();ok(a.size()==2,"only two final arms");
  ok(a.get(0)[0]==8&&a.get(0)[1]==2&&a.get(0)[3]==2&&a.get(0)[4]==0&&a.get(0)[5]==0,"legacy 0.5 exact route no trace");
  ok(a.get(1)[0]==16&&a.get(1)[3]==1&&a.get(1)[4]==1&&a.get(1)[5]==1,"candidate musical trace");
  BenchJournal.Config optional=new BenchJournal.Config(245,30,180,25,3,40,8,true,true,4,true,true,false,false,true,true);
  ok(optional.matrix().size()==4,"16 stress and 32 musical only explicit");
  File dir=Files.createTempDirectory("flow7-final").toFile();BenchJournal j=new BenchJournal(dir,c,Collections.emptyMap());
  j.begin();j.progress(clean(2,0),0,0,24,27,0.2f);j.end("PARTIAL","USER_STOP",0,false);
  ok(j.next()==0&&j.attempts()==1,"STOP retains reference attempt");
  j.begin();j.progress(clean(2,0),0,0,24,27,0.2f);j.end("COMPLETE","TARGET_REACHED",0,true);
  int a2=j.begin();j.progress(clean(1,1),0,0,24,27,0.2f);
  byte[] prod=new byte[(10+48)*4],cb=new byte[(10+15)*4];java.nio.ByteBuffer bp=java.nio.ByteBuffer.wrap(prod).order(java.nio.ByteOrder.LITTLE_ENDIAN),bc=java.nio.ByteBuffer.wrap(cb).order(java.nio.ByteOrder.LITTLE_ENDIAN);
  for(int x:new int[]{0x36434c46,1,1,48,1,1,0,64,32,64})bp.putInt(x);
  for(int x:new int[]{0x36434c46,1,2,15,1,1,0,64,32,64})bc.putInt(x);
  j.noteTrace(a2,TraceFiles.save(j.file,a2,1,prod),TraceFiles.save(j.file,a2,2,cb),"SAVED");
  j.end("COMPLETE","TARGET_REACHED",0,true);
  ok(j.finalAssessment().equals("EVIDENCE_READY_REVIEW"),"both clean comparable and duration gate");
  BenchJournal r=new BenchJournal(j.file);ok(r.cfg.finalCampaign&&r.finished()&&r.finalAssessment().equals("EVIDENCE_READY_REVIEW"),"final campaign reopen");
  BenchJournal pilot=new BenchJournal(dir,new BenchJournal.Config(10,30,180,25,3,40,8,true,false,4,true,true,false,false,true,false),Collections.emptyMap());
  pilot.begin();pilot.progress(clean(2,0),0,0,24,27,0.2f);pilot.end("COMPLETE","TARGET_REACHED",0,true);
  pilot.begin();pilot.progress(clean(1,1),0,0,24,27,0.2f);pilot.end("COMPLETE","TARGET_REACHED",0,true);
  ok(pilot.finalAssessment().equals("PILOT_ONLY"),"short test never final");
  File l=ListeningEvidence.create(dir,Collections.singletonMap("model","T"),clean(1,1),0,14000);
  ok(ListeningEvidence.read(l).getProperty("perception").equals("NOT_EVALUATED"),"no invented hearing");
  ListeningEvidence.observe(l,"CUTS_OR_DISTORTION");ok(ListeningEvidence.read(l).getProperty("perception").equals("CUTS_OR_DISTORTION"),"explicit perception saved");
  ByteArrayOutputStream o=new ByteArrayOutputStream();BenchJournal.export(dir,o);Set<String> names=new HashSet<>();try(ZipInputStream z=new ZipInputStream(new ByteArrayInputStream(o.toByteArray()))){for(ZipEntry e;(e=z.getNextEntry())!=null;){names.add(e.getName());z.readAllBytes();}}
  ok(names.contains("listening/"+l.getName())&&names.contains("listening.csv"),"listening evidence separate ZIP");
  System.out.println("TOTAL "+n);
 }
}
