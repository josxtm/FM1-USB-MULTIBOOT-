package org.fm1.flowlab;

import java.io.*;
import java.util.*;
import java.util.zip.*;

/** Persistent benchmark journal. No dependencies on Android or DSP. Single owner (UI thread).
 * Each commit replaces a complete, fsynced snapshot in the same directory.
 * Previous campaign files are retained; attempts are append-only and never overwritten by retries.
 */
final class BenchJournal {
    static final int[] TRACKS={1,2,4,8,16,32}, WORKERS={1,2,4,8};
    static final String SCHEMA="fm1-flow-auto/1";
    static final String[] METRICS={"blocks","late_blocks","max_us","total_us","xruns","fifo_gaps","missing_frames","device_buffer_frames","audio_api","workers_actual","gates_accepted","zero_mix_skips","producer_elapsed_us","oboe_latency_us","fifo_frames_bound","callback_frames","p99_us_bound","window_mean_us","window_late"};
    static final class Config {
        final int seconds,coolSeconds,maxCoolSeconds,latePercent,thermalLimit,batteryLimit,cpu;
        Config(int seconds,int cool,int maxCool,int late,int thermal,int battery,int cpu) {
            if(seconds<5||seconds>245||cool<0||cool>300||maxCool<cool||maxCool>1800||
               late<1||late>100||thermal<1||thermal>3||battery<35||battery>45||cpu<1)
                throw new IllegalArgumentException("Configuración fuera de límites");
            this.seconds=seconds;coolSeconds=cool;maxCoolSeconds=maxCool;latePercent=late;
            thermalLimit=thermal;batteryLimit=battery;this.cpu=cpu;
        }
        int targetBlocks(){return (int)Math.ceil(seconds*48000.0/256);}
        List<int[]> matrix(){List<int[]> out=new ArrayList<>();for(int n:TRACKS)for(int w:WORKERS)
            if(w<=n&&w<=Math.max(1,cpu-1))out.add(new int[]{n,w});return out;}
        void write(Properties p){p.setProperty("seconds",""+seconds);p.setProperty("cool",""+coolSeconds);p.setProperty("maxCool",""+maxCoolSeconds);p.setProperty("late",""+latePercent);p.setProperty("thermal",""+thermalLimit);p.setProperty("battery",""+batteryLimit);p.setProperty("cpu",""+cpu);}
        static Config read(Properties p){return new Config(num(p,"seconds"),num(p,"cool"),num(p,"maxCool"),num(p,"late"),num(p,"thermal"),num(p,"battery"),num(p,"cpu"));}
    }
    static int num(Properties p,String k){return Integer.parseInt(p.getProperty(k));}
    static long lng(Properties p,String k,long fallback){try{return Long.parseLong(p.getProperty(k));}catch(Exception e){return fallback;}}
    final File file; final Properties p; final Config cfg;
    BenchJournal(File dir,Config config,Map<String,String> device)throws IOException{
        if(!dir.isDirectory()&&!dir.mkdirs())throw new IOException("No se pudo crear el historial");
        file=new File(dir,UUID.randomUUID()+".properties");cfg=config;p=new Properties();
        p.setProperty("schema",SCHEMA);p.setProperty("created_utc_ms",""+System.currentTimeMillis());p.setProperty("next","0");p.setProperty("attempts","0");p.setProperty("state","READY");
        cfg.write(p); for(Map.Entry<String,String> e:device.entrySet())p.setProperty("device."+e.getKey(),e.getValue());save();
    }
    BenchJournal(File path)throws IOException{
        file=path;p=new Properties();try(InputStream in=new FileInputStream(file)){p.load(in);}
        if(!SCHEMA.equals(p.getProperty("schema")))throw new IOException("Formato no admitido");
        cfg=Config.read(p);if(next()<0||next()>size()||attempts()<0||attempts()>10000)throw new IOException("Índice inválido");
    }
    int next(){return num(p,"next");} int size(){return cfg.matrix().size();} int attempts(){return num(p,"attempts");}
    boolean finished(){return next()==size();} String state(){return p.getProperty("state");}
    String key(int a,String k){return "attempt."+a+"."+k;}
    String get(int a,String k){return p.getProperty(key(a,k),"");}
    void put(int a,String k,Object value){p.setProperty(key(a,k),String.valueOf(value));}
    int begin()throws IOException{
        if(finished()||"RUNNING".equals(state()))throw new IllegalStateException("Ensayo activo o finalizado");
        int a=attempts(),i=next();int[] pair=cfg.matrix().get(i);
        put(a,"index",i);put(a,"tracks",pair[0]);put(a,"workers_requested",pair[1]);put(a,"target_blocks",cfg.targetBlocks());put(a,"status","RUNNING");put(a,"started_utc_ms",System.currentTimeMillis());
        p.setProperty("attempts",""+(a+1));p.setProperty("state","RUNNING");save();return a;
    }
    void progress(long[] stats,int thermalStart,int thermalMax,float batteryStart,float batteryMax,float headroom)throws IOException{
        if(!"RUNNING".equals(state()))return;
        int a=attempts()-1;for(int i=0;i<METRICS.length;i++)put(a,METRICS[i],i<stats.length?stats[i]:-1);
        put(a,"thermal_start",thermalStart);put(a,"thermal_max",thermalMax);put(a,"battery_start_c",Float.isFinite(batteryStart)?batteryStart:"N/D");put(a,"battery_max_c",Float.isFinite(batteryMax)?batteryMax:"N/D");put(a,"thermal_headroom",Float.isFinite(headroom)?headroom:"N/D");
        put(a,"checkpoint_utc_ms",System.currentTimeMillis());save();
    }
    void end(String status,String reason,int nativeCode,boolean advance)throws IOException{
        if(!"RUNNING".equals(state()))throw new IllegalStateException("No hay ensayo en curso");
        int a=attempts()-1;put(a,"status",status);put(a,"reason",reason);put(a,"native_code",nativeCode);put(a,"ended_utc_ms",System.currentTimeMillis());
        if(advance)p.setProperty("next",""+(next()+1));
        p.setProperty("state",finished()?"COMPLETE":advance?"COOLING":"PAUSED");save();
    }
    void pause(String why)throws IOException{
        if("RUNNING".equals(state()))throw new IllegalStateException("Finalizar antes de pausar");
        if(!finished()){p.setProperty("state","PAUSED");p.setProperty("pause_reason",why);save();}
    }
    void recover()throws IOException{
        if("RUNNING".equals(state()))end("PARTIAL","PROCESS_INTERRUPTED",-1,false);
        else if("COOLING".equals(state()))pause("PROCESS_INTERRUPTED");
    }
    void save()throws IOException{
        File tmp=new File(file.getParentFile(),file.getName()+".tmp");
        try(FileOutputStream out=new FileOutputStream(tmp)){p.store(out,"FM1 Auto Benchmark journal v1");out.flush();out.getFD().sync();}
        try{java.nio.file.Files.move(tmp.toPath(),file.toPath(),java.nio.file.StandardCopyOption.ATOMIC_MOVE,java.nio.file.StandardCopyOption.REPLACE_EXISTING);}
        catch(IOException e){tmp.delete();throw e;}
        // Directory fsync is best effort on Android filesystems; regular-file fsync and atomic rename are mandatory.
        try(java.nio.channels.FileChannel d=java.nio.channels.FileChannel.open(file.getParentFile().toPath(),java.nio.file.StandardOpenOption.READ)){d.force(true);}catch(IOException|UnsupportedOperationException ignored){}
    }
    static boolean thermalBlocked(int current,float battery,Config c){return current>=c.thermalLimit||(Float.isFinite(battery)&&battery>=c.batteryLimit);}
    static boolean overloaded(long[] s,Config c){return s.length>=19&&s[0]>=188&&s[18]>=0&&s[18]*100>=188L*c.latePercent;}
    static final class OverloadMonitor {
        long lastWindow=-1,gaps=-1,xruns=-1;int consecutive=0;
        boolean observe(long[] s,Config c){
            long window=s[0]/188;if(window<2||window==lastWindow)return consecutive>=3;
            boolean bad=overloaded(s,c);
            if(gaps>=0&&s[5]-gaps>=20)bad=true;
            if(xruns>=0&&s[4]>=0&&s[4]-xruns>=3)bad=true;
            consecutive=bad?consecutive+1:0;gaps=s[5];xruns=s[4];lastWindow=window;return consecutive>=3;
        }
    }
    static String decision(long[] stats,Config c,int thermal,float battery,boolean overload,long elapsedMs){
        if(thermalBlocked(thermal,battery,c))return "THERMAL";
        if(thermal<0&&!Float.isFinite(battery))return "THERMAL_SENSOR_LOST";
        if(stats[0]>=c.targetBlocks())return "TARGET_REACHED";
        if(overload)return "OVERLOAD";
        if(elapsedMs>1000L*(2*c.seconds+30))return "WALL_TIMEOUT";
        return "";
    }
    static List<BenchJournal> history(File dir)throws IOException{
        List<BenchJournal> result=new ArrayList<>();File[] fs=dir.listFiles((d,n)->n.endsWith(".properties"));
        if(fs!=null)for(File f:fs){try{result.add(new BenchJournal(f));}catch(Exception e){/* damaged file unchanged, visible via raw export */}}
        result.sort((a,b)->Long.compare(lng(b.p,"created_utc_ms",0),lng(a.p,"created_utc_ms",0)));return result;
    }
    static String esc(String s){return "\""+s.replace("\"","\"\"")+"\"";}
    static final String[] EXTRA={"index","tracks","workers_requested","target_blocks","status","reason","native_code","started_utc_ms","checkpoint_utc_ms","ended_utc_ms","thermal_start","thermal_max","battery_start_c","battery_max_c","thermal_headroom"};
    String csv(){
        StringBuilder b=new StringBuilder("campaign,attempt");for(String k:EXTRA)b.append(',').append(k);for(String k:METRICS)b.append(',').append(k);b.append('\n');
        for(int a=0;a<attempts();a++){b.append(esc(file.getName())).append(',').append(a);for(String k:EXTRA)b.append(',').append(esc(get(a,k)));for(String k:METRICS)b.append(',').append(esc(get(a,k)));b.append('\n');}return b.toString();
    }
    static String jsonString(String s){StringBuilder b=new StringBuilder("\"");for(char ch:s.toCharArray()){if(ch=='"'||ch=='\\')b.append('\\').append(ch);else if(ch<32)b.append(String.format(Locale.ROOT,"\\u%04x",(int)ch));else b.append(ch);}return b.append('"').toString();}
    String json(){StringBuilder b=new StringBuilder("{");List<String> keys=new ArrayList<>(p.stringPropertyNames());Collections.sort(keys);for(String k:keys){if(b.length()>1)b.append(',');b.append(jsonString(k)).append(':').append(jsonString(p.getProperty(k)));}return b.append("}").toString();}
    static String html(String s){return s.replace("&","&amp;").replace("<","&lt;").replace(">","&gt;").replace("\"","&quot;");}
    static void entry(ZipOutputStream z,String name,String text)throws IOException{z.putNextEntry(new ZipEntry(name));z.write(text.getBytes(java.nio.charset.StandardCharsets.UTF_8));z.closeEntry();}
    static void export(File dir,OutputStream output)throws IOException {
        List<BenchJournal> list=history(dir);
        try(ZipOutputStream z=new ZipOutputStream(output)){
            StringBuilder csv=new StringBuilder(),json=new StringBuilder("["),report=new StringBuilder("<!doctype html><meta charset=utf-8><meta name=viewport content='width=device-width,initial-scale=1'><title>FM1 Flow Lab 0.4.1</title><style>body{font:16px system-ui;background:#111820;color:#eee;margin:24px}h1,h2{color:#70f5c1}table{border-collapse:collapse;width:100%}th,td{border-bottom:1px solid #536474;padding:9px;text-align:left}section{overflow:auto}</style><h1>FM1 · Auto Benchmark 0.4.1</h1><p>Modo silencioso: solo salida final. Gates aceptados no equivalen a voces físicas. N/D significa sin medición. Los parciales y errores se conservan.</p>");
            for(BenchJournal j:list){String c=j.csv();if(csv.length()==0)csv.append(c);else csv.append(c.substring(c.indexOf('\n')+1));if(json.length()>1)json.append(',');json.append(j.json());
                report.append("<h2>").append(html(j.file.getName())).append("</h2><p>").append(html(j.state())).append(" · ").append(j.next()).append('/').append(j.size()).append(" combinaciones clasificadas · ").append(j.cfg.seconds).append(" s objetivo por prueba</p><p>").append(html(j.p.getProperty("device.model","N/D"))).append(" · Android API ").append(html(j.p.getProperty("device.api","N/D"))).append("</p><section><table><tr><th>Pistas</th><th>Workers</th><th>Resultado</th><th>Bloques</th><th>DSP medio µs</th><th>XRuns</th><th>Vacíos</th><th>Térmico máx.</th></tr>");
                for(int a=0;a<j.attempts();a++){long blocks=lng(j.p,j.key(a,"blocks"),0),total=lng(j.p,j.key(a,"total_us"),-1);report.append("<tr>");for(String v:new String[]{j.get(a,"tracks"),j.get(a,"workers_requested")+" / "+j.get(a,"workers_actual"),j.get(a,"status")+" "+j.get(a,"reason"),j.get(a,"blocks"),blocks>0&&total>=0?Long.toString(total/blocks):"N/D",j.get(a,"xruns"),j.get(a,"fifo_gaps"),j.get(a,"thermal_max")})report.append("<td>").append(html(v)).append("</td>");report.append("</tr>");}report.append("</table></section>");
            }
            if(csv.length()==0)csv.append("campaign,attempt\n");entry(z,"results.csv",csv.toString());entry(z,"results.json",json.append(']').toString());entry(z,"report.html",report.toString());
            StringBuilder meta=new StringBuilder("[");for(BenchJournal j:list){if(meta.length()>1)meta.append(',');meta.append("{\"campaign\":").append(jsonString(j.file.getName()));for(String k:new TreeSet<>(j.p.stringPropertyNames()))if(k.startsWith("device."))meta.append(',').append(jsonString(k.substring(7))).append(':').append(jsonString(j.p.getProperty(k)));meta.append('}');}entry(z,"devices.json",meta.append(']').toString());
            File[] files=dir.listFiles((d,n)->n.endsWith(".properties"));if(files!=null)for(File f:files){z.putNextEntry(new ZipEntry("journal/"+f.getName()));try(InputStream in=new FileInputStream(f)){byte[] buf=new byte[4096];for(int n;(n=in.read(buf))!=-1;)z.write(buf,0,n);}z.closeEntry();}
        }
    }
}

