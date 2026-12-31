package org.fm1.flowlab;
import java.io.*;import java.nio.file.*;import java.util.*;
/** Subjective listening is voluntary and separate from silent target admission. */
final class ListeningEvidence {
 static File create(File dir,Map<String,String> device,long[] stats,int nativeCode,long wallMs)throws IOException{
  if(!dir.isDirectory()&&!dir.mkdirs())throw new IOException("history");
  File f=new File(dir,UUID.randomUUID()+".listen.properties");Properties p=new Properties();
  p.setProperty("schema","fm1-audition/1");p.setProperty("utc_ms",""+System.currentTimeMillis());p.setProperty("perception","NOT_EVALUATED");p.setProperty("wall_ms",""+wallMs);p.setProperty("max_requested_blocks","2625");p.setProperty("tracks","16");p.setProperty("workers_requested","2");p.setProperty("workload","SCORE-006");p.setProperty("native_code",""+nativeCode);
  for(Map.Entry<String,String> e:device.entrySet())p.setProperty("device."+e.getKey(),e.getValue());
  for(int i=0;i<BenchJournal.METRICS.length&&i<stats.length;i++)p.setProperty(BenchJournal.METRICS[i],Long.toString(stats[i]));
  save(f,p);return f;
 }
 static Properties read(File f)throws IOException{Properties p=new Properties();try(InputStream in=new FileInputStream(f)){p.load(in);}if(!"fm1-audition/1".equals(p.getProperty("schema")))throw new IOException("format");return p;}
 static void observe(File f,String perception)throws IOException{
  if(!Arrays.asList("NO_CUTS_PERCEIVED","CUTS_OR_DISTORTION","NOT_EVALUATED").contains(perception))throw new IOException("invalid observation");
  Properties p=read(f);p.setProperty("perception",perception);p.setProperty("perception_utc_ms",""+System.currentTimeMillis());save(f,p);
 }
 static void save(File f,Properties p)throws IOException{
  File tmp=new File(f.getParentFile(),f.getName()+".tmp");
  try(FileOutputStream out=new FileOutputStream(tmp)){p.store(out,"FM1 voluntary audition; no audio recording");out.flush();out.getFD().sync();}
  try{Files.move(tmp.toPath(),f.toPath(),StandardCopyOption.ATOMIC_MOVE,StandardCopyOption.REPLACE_EXISTING);}catch(IOException e){tmp.delete();throw e;}
 }
}
