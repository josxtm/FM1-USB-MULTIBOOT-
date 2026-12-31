package org.fm1.flowlab;
import java.io.*;import java.nio.*;import java.nio.file.*;import java.security.*;import java.util.*;
/** Files written only after native stream close; immutable attempt-specific trace copies. */
final class TraceFiles {
 static final int MAGIC=0x36434c46,MAX_RECORDS=16384;
 static final class Receipt{
  final String name,sha;final int kind,count,seen,dropped,size;
  Receipt(String n,String h,int k,int c,int s,int d,int size){name=n;sha=h;kind=k;count=c;seen=s;dropped=d;this.size=size;}
 }
 static Receipt inspect(String name,int expected,byte[] b)throws IOException{
  if(b==null||b.length<40||b.length>4_000_000)throw new IOException("Trace unavailable/size");
  ByteBuffer q=ByteBuffer.wrap(b).order(ByteOrder.LITTLE_ENDIAN);int magic=q.getInt(),ver=q.getInt(),kind=q.getInt(),fields=q.getInt(),count=q.getInt(),seen=q.getInt(),dropped=q.getInt();
  if(magic!=MAGIC||ver!=1||kind!=expected||kind<1||kind>2||fields!=(kind==1?48:15)||count<0||count>MAX_RECORDS||seen<count||dropped<0||b.length!=(10L+(long)count*fields)*4)throw new IOException("Trace format");
  try{byte[] hash=MessageDigest.getInstance("SHA-256").digest(b);StringBuilder h=new StringBuilder();for(byte x:hash)h.append(String.format(Locale.ROOT,"%02x",x&255));return new Receipt(name,h.toString(),kind,count,seen,dropped,b.length);}
  catch(NoSuchAlgorithmException e){throw new IOException(e);}
 }
 static Receipt save(File journal,int attempt,int kind,byte[] b)throws IOException{
  String name=journal.getName()+"-a"+attempt+"-"+(kind==1?"producer":"callback")+".f6trace";
  Receipt r=inspect(name,kind,b);File dest=new File(journal.getParentFile(),name),tmp=new File(journal.getParentFile(),name+".tmp");
  if(dest.exists())throw new IOException("Trace already exists");
  try(FileOutputStream out=new FileOutputStream(tmp)){out.write(b);out.flush();out.getFD().sync();}
  try{Files.move(tmp.toPath(),dest.toPath(),StandardCopyOption.ATOMIC_MOVE);}catch(IOException e){tmp.delete();throw e;}
  return r;
 }
 static final String SCHEMA="{\"magic\":\"FLC6\",\"version\":1,\"unit\":\"uint32 little endian; timestamps and durations in microseconds, relative to session origin; 4294967295=N/D\",\"header\":[\"magic\",\"version\",\"kind\",\"fields\",\"records\",\"seen\",\"dropped\",\"stride\",\"pre\",\"post\"],\"producer\":[\"block_id\",\"begin_us\",\"event_end_us\",\"render_end_us\",\"commit_us\",\"cycle_us\",\"wait_requested_us\",\"wait_actual_us\",\"profile_us\",\"query_us\",\"after_aux_us\",\"depth_before_frames\",\"depth_after_frames\",\"valid_consumed\",\"gap_epoch\",\"events\",\"gates\",\"dispatch_us\",\"barrier_us\",\"mix_us\",\"8 lanes x event/render/wake us\",\"policy\",\"workload\",\"previous_trace_us\",\"callback_frames\"],\"callback\":[\"callback_id\",\"begin_us\",\"end_us\",\"requested\",\"valid\",\"missing\",\"depth_before\",\"depth_after\",\"first_block\",\"last_block\",\"offset_before\",\"offset_after\",\"cumulative_valid\",\"gap_epoch\",\"flags bit0 silent bit1 stopping\"],\"sampling\":\"64 stride plus pre32/post64 on gap; capacity 16384 per writer; records may be out of order, order by ID; drops explicit\"}";
}
