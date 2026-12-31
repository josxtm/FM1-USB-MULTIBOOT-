package org.fm1.flowlab;

import java.io.*;
import java.util.*;
import java.util.zip.*;
import java.nio.file.Files;

/** Persistent benchmark journal. No dependencies on Android or DSP. Single owner (UI thread).
 * Each commit replaces a complete, fsynced snapshot in the same directory.
 * Previous campaign files are retained; attempts are append-only and never overwritten by retries.
 */
final class BenchJournal {
    static final int[] TRACKS={1,2,4,8,16,32}, WORKERS={1,2,4,8};
    static final String SCHEMA="fm1-flow-auto/1";
    static final String[] BASE_METRICS={"blocks","late_blocks","max_us","total_us","xruns","fifo_gaps","missing_frames","device_buffer_frames","audio_api","workers_actual","gates_accepted","zero_mix_skips","producer_elapsed_us","oboe_latency_us","fifo_frames_bound","callback_frames","p99_us_bound","window_mean_us","window_late"};
    static final String[] GLOBAL_FIELDS={"profile_requested","profile_effective","lanes_actual","allowed_cpu_count","allowed_mask_low64","dispatch_mean_us","dispatch_max_us","dispatch_p99_us","barrier_mean_us","barrier_max_us","barrier_p99_us","mix_mean_us","mix_max_us","mix_p99_us","aggregation_mean_ns","aggregation_max_ns","profile_blocks","topology_known"};
    static final String[] LANE_FIELDS={"tracks","target_cpu","first_cpu","last_cpu","mask_low64","allowed_count","affinity_errno","nice","initial_cpu_max_freq_khz","initial_cpu_capacity","event_mean_us","event_max_us","event_p99_us","render_mean_us","render_max_us","render_p99_us","wake_mean_us","wake_max_us","wake_p99_us","job_mean_us","job_max_us","job_p99_us"};
    static final String[] RT_FIELDS={"cycle_policy","workload","trace_enabled","producer_trace_seen","producer_trace_stored","producer_trace_dropped","callback_trace_seen","callback_trace_stored","callback_trace_dropped","cycle_mean_us","cycle_max_us","cycle_p99_us","non_sleep_mean_us","non_sleep_max_us","non_sleep_p99_us","full_polls","wait_requested_total_us","wait_actual_total_us","wake_overshoot_max_us","profile_calls","profile_total_us","profile_max_us","oboe_queries","oboe_query_total_us","oboe_query_max_us","producer_trace_total_us","producer_trace_max_us","callback_trace_total_us","callback_trace_max_us","valid_consumed_frames","depth_min_sampled_frames","depth_max_sampled_frames","depth_last_sampled_frames","notes_on_issued","notes_off_issued","automation_issued","gates_peak_total","gates_sum_over_blocks","cycle_samples","trace_ready","rt_blocks_sampled","stop_requested_us","stop_phase_gaps","audible_unmuted_frames","audible_cap_frames"};
    static final String[] METRICS=metricNames();
    static String[] metricNames(){List<String> m=new ArrayList<>(Arrays.asList(BASE_METRICS));m.addAll(Arrays.asList(GLOBAL_FIELDS));for(int i=0;i<8;i++)for(String k:LANE_FIELDS)m.add("lane"+i+"_"+k);m.addAll(Arrays.asList(RT_FIELDS));for(int i=0;i<32;i++){m.add("track"+i+"_gate_max");m.add("track"+i+"_gate_sum");}return m.toArray(new String[0]);}
    static String profileName(int p){return p==0?"REFERENCIA":p==1?"OPTIMIZADO":p==2?"AFINIDAD":"N/D";}
    static final class Config {
        final int seconds,coolSeconds,maxCoolSeconds,latePercent,thermalLimit,batteryLimit,cpu,profileSelection;
        final boolean focus,explore,realtimeCampaign,trace,affinityArm,noTraceArm,finalCampaign,extraStress;
        Config(int seconds,int cool,int maxCool,int late,int thermal,int battery,int cpu){this(seconds,cool,maxCool,late,thermal,battery,cpu,false,false,0);}
        Config(int seconds,int cool,int maxCool,int late,int thermal,int battery,int cpu,boolean focus,boolean explore,int profile){this(seconds,cool,maxCool,late,thermal,battery,cpu,focus,explore,profile,false,false,false,false);}
        Config(int seconds,int cool,int maxCool,int late,int thermal,int battery,int cpu,boolean focus,boolean explore,int profile,boolean realtimeCampaign,boolean trace,boolean affinityArm,boolean noTraceArm){this(seconds,cool,maxCool,late,thermal,battery,cpu,focus,explore,profile,realtimeCampaign,trace,affinityArm,noTraceArm,false,false);}
        Config(int seconds,int cool,int maxCool,int late,int thermal,int battery,int cpu,boolean focus,boolean explore,int profile,boolean realtimeCampaign,boolean trace,boolean affinityArm,boolean noTraceArm,boolean finalCampaign,boolean extraStress) {
            if(seconds<5||seconds>245||cool<0||cool>300||maxCool<cool||maxCool>1800||
               late<1||late>100||thermal<1||thermal>3||battery<35||battery>45||cpu<1||profile<0||profile>4||(finalCampaign&&cpu<3))
                throw new IllegalArgumentException("Configuración fuera de límites");
            this.seconds=seconds;coolSeconds=cool;maxCoolSeconds=maxCool;latePercent=late;
            thermalLimit=thermal;batteryLimit=battery;this.cpu=cpu;this.focus=focus;this.explore=explore;profileSelection=profile;this.realtimeCampaign=realtimeCampaign;this.trace=trace;this.affinityArm=affinityArm;this.noTraceArm=noTraceArm;this.finalCampaign=finalCampaign;this.extraStress=extraStress;
        }
        int targetBlocks(){return (int)Math.ceil(seconds*48000.0/256);}
        List<int[]> matrix(){
            List<int[]> out=new ArrayList<>();
            if(finalCampaign){
                out.add(new int[]{8,2,1,2,0,0}); // original 0.5 source path, no new callback observation
                out.add(new int[]{16,2,1,1,1,trace?1:0});
                if(extraStress)out.add(new int[]{16,2,1,1,0,trace?1:0});
                if(explore)out.add(new int[]{32,2,1,1,1,trace?1:0});
                return out;
            }
            if(realtimeCampaign){
                int w=Math.max(1,Math.min(2,cpu-1)),t=trace?1:0;
                out.add(new int[]{8,w,1,1,0,t});out.add(new int[]{16,w,1,0,0,t});out.add(new int[]{16,w,1,1,0,t});
                out.add(new int[]{16,w,1,1,1,t});if(explore&&w==2)out.add(new int[]{32,w,1,1,1,t});
                if(affinityArm&&w==2)out.add(new int[]{16,w,2,1,0,t});if(noTraceArm&&trace)out.add(new int[]{16,w,1,1,0,0});
                return out;
            }
            for(int n:TRACKS)for(int w:WORKERS){
                if(w>n||w>Math.max(1,cpu-1))continue;
                if(focus&&!((n==8||n==16)&&(w==1||w==2))&&!(explore&&((n==16&&w==4)||(n==32&&w==2))))continue;
                if(profileSelection==3){out.add(new int[]{n,w,0});out.add(new int[]{n,w,1});}
                else if(profileSelection==4){out.add(new int[]{n,w,1});if(n==16&&w==2)out.add(new int[]{n,w,2});}
                else out.add(new int[]{n,w,profileSelection});
            }
            return out;
        }
        void write(Properties p){p.setProperty("seconds",""+seconds);p.setProperty("cool",""+coolSeconds);p.setProperty("maxCool",""+maxCoolSeconds);p.setProperty("late",""+latePercent);p.setProperty("thermal",""+thermalLimit);p.setProperty("battery",""+batteryLimit);p.setProperty("cpu",""+cpu);p.setProperty("focus",""+focus);p.setProperty("explore",""+explore);p.setProperty("profile_selection",""+profileSelection);p.setProperty("realtime_campaign",""+realtimeCampaign);p.setProperty("trace",""+trace);p.setProperty("affinity_arm",""+affinityArm);p.setProperty("no_trace_arm",""+noTraceArm);p.setProperty("final_campaign",""+finalCampaign);p.setProperty("extra_stress",""+extraStress);}
        static Config read(Properties p){return new Config(num(p,"seconds"),num(p,"cool"),num(p,"maxCool"),num(p,"late"),num(p,"thermal"),num(p,"battery"),num(p,"cpu"),Boolean.parseBoolean(p.getProperty("focus","false")),Boolean.parseBoolean(p.getProperty("explore","false")),Integer.parseInt(p.getProperty("profile_selection","0")),Boolean.parseBoolean(p.getProperty("realtime_campaign","false")),Boolean.parseBoolean(p.getProperty("trace","false")),Boolean.parseBoolean(p.getProperty("affinity_arm","false")),Boolean.parseBoolean(p.getProperty("no_trace_arm","false")),Boolean.parseBoolean(p.getProperty("final_campaign","false")),Boolean.parseBoolean(p.getProperty("extra_stress","false")));}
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
        put(a,"index",i);put(a,"tracks",pair[0]);put(a,"workers_requested",pair[1]);put(a,"profile_config",pair[2]);put(a,"policy_config",pair.length>3?pair[3]:0);put(a,"workload_config",pair.length>4?pair[4]:0);put(a,"trace_config",pair.length>5?pair[5]:0);put(a,"target_blocks",cfg.targetBlocks());put(a,"status","RUNNING");put(a,"started_utc_ms",System.currentTimeMillis());
        p.setProperty("attempts",""+(a+1));p.setProperty("state","RUNNING");save();return a;
    }
    void progress(long[] stats,int thermalStart,int thermalMax,float batteryStart,float batteryMax,float headroom)throws IOException{
        if(!"RUNNING".equals(state()))return;
        int a=attempts()-1;for(int i=0;i<METRICS.length;i++)put(a,METRICS[i],i<stats.length?stats[i]:-1);
        put(a,"thermal_start",thermalStart);put(a,"thermal_max",thermalMax);put(a,"battery_start_c",Float.isFinite(batteryStart)?batteryStart:"N/D");put(a,"battery_max_c",Float.isFinite(batteryMax)?batteryMax:"N/D");put(a,"thermal_headroom",Float.isFinite(headroom)?headroom:"N/D");
        put(a,"checkpoint_utc_ms",System.currentTimeMillis());save();
    }
    void noteTrace(int attempt,TraceFiles.Receipt producer,TraceFiles.Receipt callback,String state)throws IOException{
        if(attempt<0||attempt>=attempts())throw new IOException("Trace attempt");
        put(attempt,"trace_status",state);
        for(TraceFiles.Receipt r:new TraceFiles.Receipt[]{producer,callback})if(r!=null){String k=r.kind==1?"producer_trace_":"callback_trace_";put(attempt,k+"file",r.name);put(attempt,k+"sha256",r.sha);put(attempt,k+"bytes",r.size);}
        save();
    }
    void end(String status,String reason,int nativeCode,boolean advance)throws IOException{
        if(!"RUNNING".equals(state()))throw new IllegalStateException("No hay ensayo en curso");
        int a=attempts()-1;put(a,"status",status);put(a,"reason",reason);put(a,"native_code",nativeCode);put(a,"ended_utc_ms",System.currentTimeMillis());put(a,"rt_assessment",assessment(a,status));
        if(advance)p.setProperty("next",""+(next()+1));
        p.setProperty("state",finished()?"COMPLETE":advance?"COOLING":"PAUSED");if(cfg.finalCampaign)p.setProperty("final_assessment",finalAssessment());save();
    }
    String finalAssessment(){
        if(!cfg.finalCampaign)return "NOT_FINAL_CAMPAIGN";
        if(cfg.seconds!=245)return "PILOT_ONLY";
        if(next()<2)return "PENDING_REQUIRED_ARMS";
        int[] last={-1,-1};
        for(int a=0;a<attempts();a++){int ix=(int)lng(p,key(a,"index"),-1);if(ix>=0&&ix<2)last[ix]=a;}
        for(int i=0;i<2;i++){
            int a=last[i];if(a<0)return "PENDING_REQUIRED_ARMS";
            if(!"COMPLETE".equals(get(a,"status"))||!"TARGET_CLEAN".equals(get(a,"rt_assessment"))||lng(p,key(a,"blocks"),0)<cfg.targetBlocks())return "TARGET_DEGRADED_OR_INCOMPLETE";
            if(lng(p,key(a,"tracks"),-1)!=(i==0?8:16)||lng(p,key(a,"workers_actual"),-1)!=2||lng(p,key(a,"profile_effective"),-1)!=1||lng(p,key(a,"policy_config"),-1)!=(i==0?2:1)||lng(p,key(a,"cycle_policy"),-1)!=(i==0?2:1)||lng(p,key(a,"workload_config"),-1)!=(i==0?0:1)||lng(p,key(a,"workload"),-1)!=(i==0?0:1))return "PROFILE_MISMATCH";
            if(lng(p,key(a,"trace_config"),0)==1&&(!"SAVED".equals(get(a,"trace_status"))||lng(p,key(a,"producer_trace_stored"),0)<=0||lng(p,key(a,"callback_trace_stored"),0)<=0||lng(p,key(a,"producer_trace_dropped"),-1)!=0||lng(p,key(a,"callback_trace_dropped"),-1)!=0))return "TRACE_REVIEW";
            long t0=lng(p,key(a,"thermal_start"),-1),tm=lng(p,key(a,"thermal_max"),-1);
            if(t0<0||tm<0||tm>t0||tm>=cfg.thermalLimit)return "THERMAL_REVIEW";
            try{if(Float.parseFloat(get(a,"battery_max_c"))>=cfg.batteryLimit)return "THERMAL_REVIEW";}catch(NumberFormatException e){return "THERMAL_REVIEW";}
        }
        long api=lng(p,key(last[0],"audio_api"),-1),buf=lng(p,key(last[0],"device_buffer_frames"),-1);
        if(api!=1||buf<=0||api!=lng(p,key(last[1],"audio_api"),-1)||buf!=lng(p,key(last[1],"device_buffer_frames"),-1))return "ROUTE_COMPARABILITY_REVIEW";
        return "EVIDENCE_READY_REVIEW"; // never automatic production admission or acoustic assertion
    }
    String assessment(int a,String status){
        if(!"COMPLETE".equals(status))return "NOT_COMPLETE";
        long b=lng(p,key(a,"blocks"),-1),total=lng(p,key(a,"total_us"),-1),p99=lng(p,key(a,"p99_us_bound"),-1),xr=lng(p,key(a,"xruns"),-1),gaps=lng(p,key(a,"fifo_gaps"),-1),missing=lng(p,key(a,"missing_frames"),-1);
        if(b<=0||total<0||p99<0||xr<0||gaps<0||missing<0)return "TARGET_NOT_MEASURED";
        return xr==0&&gaps==0&&missing==0&&p99<=5333&&total/(double)b<=4267?"TARGET_CLEAN":"TARGET_DEGRADED";
    }
    static int recommendWorkers(File dir,int tracks,int profile,int cpu,Map<String,String> device){return recommendWorkers(dir,tracks,profile,0,cpu,device);}
    static int recommendWorkers(File dir,int tracks,int profile,int policy,int cpu,Map<String,String> device){
        int fallback=tracks<=4?1:Math.max(1,Math.min(2,cpu-1)),best=fallback;double time=Double.POSITIVE_INFINITY;
        try{for(BenchJournal j:history(dir)){
            if(j.cfg.seconds<60||j.cfg.cpu!=cpu)continue;
            boolean same=true;for(String k:new String[]{"model","processors","fmx_sha256","aot_sha256"})if(!Objects.equals(j.p.getProperty("device."+k),device.get(k))||device.get(k)==null)same=false;
            if(!same)continue;
            for(int a=0;a<j.attempts();a++){
                if(lng(j.p,j.key(a,"workload_config"),0)!=0||lng(j.p,j.key(a,"policy_config"),0)!=policy||lng(j.p,j.key(a,"tracks"),-1)!=tracks||lng(j.p,j.key(a,"profile_config"),-1)!=profile||!"TARGET_CLEAN".equals(j.get(a,"rt_assessment")))continue;
                long b=lng(j.p,j.key(a,"blocks"),0),total=lng(j.p,j.key(a,"total_us"),-1),workers=lng(j.p,j.key(a,"workers_actual"),0);
                if(workers<1||workers>Math.min(tracks,Math.max(1,cpu-1))||workers!=lng(j.p,j.key(a,"workers_requested"),-1)||b<j.cfg.targetBlocks()||total<0)continue;
                if(workers>1&&lng(j.p,j.key(a,"profile_effective"),-1)!=profile)continue;
                double mean=total/(double)b;if(mean<time){time=mean;best=(int)workers;}
            }
        }}catch(IOException ignored){}
        return best;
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
        List<BenchJournal> result=new ArrayList<>();File[] fs=dir.listFiles((d,n)->n.endsWith(".properties")&&!n.endsWith(".listen.properties"));
        if(fs!=null)for(File f:fs){try{result.add(new BenchJournal(f));}catch(Exception e){/* damaged file unchanged, visible via raw export */}}
        result.sort((a,b)->Long.compare(lng(b.p,"created_utc_ms",0),lng(a.p,"created_utc_ms",0)));return result;
    }
    static String esc(String s){return "\""+s.replace("\"","\"\"")+"\"";}
    static final String[] EXTRA={"index","tracks","workers_requested","target_blocks","status","reason","native_code","started_utc_ms","checkpoint_utc_ms","ended_utc_ms","thermal_start","thermal_max","battery_start_c","battery_max_c","thermal_headroom","profile_config","rt_assessment","policy_config","workload_config","trace_config","trace_status","producer_trace_file","producer_trace_sha256","producer_trace_bytes","callback_trace_file","callback_trace_sha256","callback_trace_bytes"};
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
            StringBuilder csv=new StringBuilder(),json=new StringBuilder("["),report=new StringBuilder("<!doctype html><meta charset=utf-8><meta name=viewport content='width=device-width,initial-scale=1'><title>FM1 Flow Lab 0.7.0</title><style>body{font:16px system-ui;background:#111820;color:#eee;margin:24px}h1,h2{color:#70f5c1}table{border-collapse:collapse;width:100%}th,td{border-bottom:1px solid #536474;padding:9px;text-align:left}section{overflow:auto}</style><h1>FM1 · Auto Benchmark 0.7.0</h1><p>Modo silencioso: solo salida final. Gates aceptados no equivalen a voces físicas. N/D significa sin medición. Los parciales y errores se conservan. COMPLETE solo indica duración; TARGET_CLEAN exige cero vacíos, XRuns y tramas perdidas, p99 ≤ 5333 µs y media ≤ 4267 µs. No certifica acústica ni capacidad universal. Perfil 0 referencia, 1 productor participante, 2 afinidad opcional; detalle por trabajador en CSV/JSON.</p>");
            for(BenchJournal j:list){String c=j.csv();if(csv.length()==0)csv.append(c);else csv.append(c.substring(c.indexOf('\n')+1));if(json.length()>1)json.append(',');json.append(j.json());
                report.append("<h2>").append(html(j.file.getName())).append("</h2><p>").append(html(j.state())).append(" · ").append(j.next()).append('/').append(j.size()).append(" combinaciones clasificadas · ").append(j.cfg.seconds).append(" s objetivo por prueba · ").append(html(j.finalAssessment())).append("</p><p>").append(html(j.p.getProperty("device.model","N/D"))).append(" · Android API ").append(html(j.p.getProperty("device.api","N/D"))).append("</p><section><table><tr><th>Pistas</th><th>Workers</th><th>Perfil solicitado/efectivo</th><th>Ciclo / carga</th><th>Resultado</th><th>Plazo objetivo</th><th>Bloques</th><th>DSP medio µs</th><th>p99 µs</th><th>Barrera µs</th><th>XRuns</th><th>Vacíos</th><th>Térmico máx.</th></tr>");
                for(int a=0;a<j.attempts();a++){long blocks=lng(j.p,j.key(a,"blocks"),0),total=lng(j.p,j.key(a,"total_us"),-1);report.append("<tr>");for(String v:new String[]{j.get(a,"tracks"),j.get(a,"workers_requested")+" / "+j.get(a,"workers_actual"),profileName((int)lng(j.p,j.key(a,"profile_config"),-1))+" / "+profileName((int)lng(j.p,j.key(a,"profile_effective"),-1)),j.get(a,"policy_config")+" / "+(lng(j.p,j.key(a,"workload_config"),0)==1?"SECUENCIA":"STRESS"),j.get(a,"status")+" "+j.get(a,"reason"),j.get(a,"rt_assessment"),j.get(a,"blocks"),blocks>0&&total>=0?Long.toString(total/blocks):"N/D",j.get(a,"p99_us_bound"),j.get(a,"barrier_mean_us"),j.get(a,"xruns"),j.get(a,"fifo_gaps"),j.get(a,"thermal_max")})report.append("<td>").append(html(v)).append("</td>");report.append("</tr>");}report.append("</table></section>");
            }
            if(csv.length()==0)csv.append("campaign,attempt\n");entry(z,"results.csv",csv.toString());entry(z,"results.json",json.append(']').toString());entry(z,"report.html",report.toString());
            StringBuilder meta=new StringBuilder("[");for(BenchJournal j:list){if(meta.length()>1)meta.append(',');meta.append("{\"campaign\":").append(jsonString(j.file.getName()));for(String k:new TreeSet<>(j.p.stringPropertyNames()))if(k.startsWith("device."))meta.append(',').append(jsonString(k.substring(7))).append(':').append(jsonString(j.p.getProperty(k)));meta.append('}');}entry(z,"devices.json",meta.append(']').toString());
            entry(z,"trace-format.json",TraceFiles.SCHEMA);
            StringBuilder ti=new StringBuilder("file,kind,records,seen,dropped,bytes,sha256,status\n");
            File[] traces=dir.listFiles((d,n)->n.endsWith(".f6trace"));if(traces!=null)for(File f:traces){
                byte[] raw;TraceFiles.Receipt r;int kind=f.getName().endsWith("-producer.f6trace")?1:2;
                try{raw=Files.readAllBytes(f.toPath());r=TraceFiles.inspect(f.getName(),kind,raw);}
                catch(IOException ex){ti.append(f.getName()).append(",,,,,,,CORRUPT_OR_UNREADABLE\n");continue;}
                z.putNextEntry(new ZipEntry("trace/"+f.getName()));z.write(raw);z.closeEntry();
                ti.append(r.name).append(',').append(kind).append(',').append(r.count).append(',').append(r.seen).append(',').append(r.dropped).append(',').append(r.size).append(',').append(r.sha).append(",OK\n");
            }entry(z,"trace_index.csv",ti.toString());
            StringBuilder listen=new StringBuilder("file,utc_ms,wall_ms,native_code,blocks,perception,route,xruns,gaps,missing_frames\n");
            File[] listening=dir.listFiles((d,n)->n.endsWith(".listen.properties"));if(listening!=null)for(File f:listening){
                Properties lp;try{lp=ListeningEvidence.read(f);}catch(IOException ex){continue;}
                z.putNextEntry(new ZipEntry("listening/"+f.getName()));try(InputStream in=new FileInputStream(f)){byte[] buf=new byte[4096];for(int k;(k=in.read(buf))!=-1;)z.write(buf,0,k);}z.closeEntry();
                listen.append(esc(f.getName()));for(String k:new String[]{"utc_ms","wall_ms","native_code","blocks","perception","audio_api","xruns","fifo_gaps","missing_frames"})listen.append(',').append(esc(lp.getProperty(k,"")));listen.append('\n');
            }entry(z,"listening.csv",listen.toString());
            File[] files=dir.listFiles((d,n)->n.endsWith(".properties")&&!n.endsWith(".listen.properties"));if(files!=null)for(File f:files){z.putNextEntry(new ZipEntry("journal/"+f.getName()));try(InputStream in=new FileInputStream(f)){byte[] buf=new byte[4096];for(int n;(n=in.read(buf))!=-1;)z.write(buf,0,n);}z.closeEntry();}
        }
    }
}

