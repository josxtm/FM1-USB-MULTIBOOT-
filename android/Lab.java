package org.fm1.flowlab;

import android.app.*;
import android.content.*;
import android.graphics.Color;
import android.media.midi.*;
import android.net.Uri;
import android.os.*;
import android.view.*;
import android.widget.*;
import java.io.*;
import java.security.MessageDigest;
import java.util.Locale;
import org.json.*;

public final class Lab extends Activity {
  static {
    System.loadLibrary("flow");
  }
  private static native long createSession();
  private static native void releaseSession(long h);
  private static native void requestStop(long h);
  private static native boolean enqueue(long h, int type, int index, float value);
  private static native int playNative(long h, byte[] raw, byte[] code, int tracks, boolean test, int workers, boolean silent, int profile, int policy, int workload, boolean trace, int maxBlocks);
  private static native byte[] traceNative(long h,int kind);
  private static native void snapshot(long h, long[] stats);
  static final String AOT_SHA = "4134df0ffa347221c7d731f4956f21b0ea599791d8945b4889e4388e69e8505c";
  long handle;
  final long[] stats = new long[BenchJournal.METRICS.length];
  byte[] aot;
  String lastRun = "Sin prueba";
  int tracks = 1, requestedWorkers = 0, schedulerProfile = 1,cyclePolicy=1,workloadMode=0;
  boolean traceMode=false,auditionNext=false,auditionActive=false;
  int thermalMax=-1,thermalStart=-1;float batteryStart=Float.NaN,batteryMax=Float.NaN,headroom=Float.NaN;long lastThermalHeadroom=0,lastThermalSample=0;
  boolean silentTest=false;
  boolean fast = false, testing = false;
  Button mode, count, parallel, profileButton,cycleButton;
  static final String HASH = "b3be5876d7417a52ddba7a2691b94f1a7a0922fde2f205e704c1c975433671bb";
  static final int MINT = 0xff70f5c1, DARK = 0xff111820, PANEL = 0xff233140;
  final Handler ui = new Handler(Looper.getMainLooper());
  final Button[] pads = new Button[16];
  final SeekBar[] sliders = new SeekBar[30];
  final float[] values = new float[30];
  final boolean[] held = new boolean[16];
  LinearLayout rack;
  TextView state, meter;
  Button midi, load, auto;
  byte[] data;
  volatile boolean sweep;
  volatile Thread owner;
  MidiDevice device;
  MidiOutputPort port;
  int midiGeneration;
  boolean active;
  int dp(int px) {
    return Math.round(px * getResources().getDisplayMetrics().density);
  }
  LinearLayout row(LinearLayout p) {
    LinearLayout l = new LinearLayout(this);
    l.setOrientation(LinearLayout.HORIZONTAL);
    p.addView(l);
    return l;
  }
  TextView label(LinearLayout p, String text, int size, int color) {
    TextView t = new TextView(this);
    t.setText(text);
    t.setTextSize(size);
    t.setTextColor(color);
    t.setPadding(dp(6), dp(5), dp(6), dp(5));
    p.addView(t);
    return t;
  }
  Button btn(LinearLayout p, String text, View.OnClickListener action) {
    Button b = new Button(this);
    b.setText(text);
    b.setTextSize(13);
    b.setAllCaps(false);
    b.setBackgroundColor(PANEL);
    b.setTextColor(Color.WHITE);
    b.setPadding(0, 0, 0, 0);
    LinearLayout.LayoutParams lp = new LinearLayout.LayoutParams(0, dp(46), 1f);
    lp.setMargins(dp(2), dp(2), dp(2), dp(2));
    p.addView(b, lp);
    b.setOnClickListener(action);
    return b;
  }
  @Override
  public void onCreate(Bundle b) {
    super.onCreate(b);
    LinearLayout root = new LinearLayout(this);
    root.setOrientation(LinearLayout.VERTICAL);
    root.setBackgroundColor(DARK);
    root.setOnApplyWindowInsetsListener((v, i) -> {
      v.setPadding(
          dp(12), i.getSystemWindowInsetTop() + dp(8), dp(12), i.getSystemWindowInsetBottom());
      return i;
    });
    setContentView(root);
    label(root, "FM1   /   FLOW LAB     ·     0.7.0", 15, MINT);
    label(root, "SYNTH LAB", 23, Color.WHITE);
    state = label(root, "Abre FM1_SYNTH_LAB_v1.fmx.json desde el dispositivo.", 14, Color.WHITE);
    LinearLayout bar = row(root);
    load = btn(bar, "Abrir FMX", v -> pick(20));
    midi = btn(bar, "MIDI", v -> connect());
    btn(bar, "STOP", v -> {
      if(campaignActive||(journal!=null&&"RUNNING".equals(journal.state())))stopCampaign("USER_STOP");
      else{stopEngine();state.setText("Detenido. Toca Iniciar para volver.");}
    });
    meter = label(root, "48 kHz   /   256 tramas   /   Oboe   /   ARM64", 13, MINT);
    meter.setOnLongClickListener(v -> {
      ClipboardManager clipboard = (ClipboardManager) getSystemService(CLIPBOARD_SERVICE);
      if (clipboard == null)
        return false;
      clipboard.setPrimaryClip(ClipData.newPlainText("FM1 Flow Lab",
          "FM1-FLOW-LAB-007 0.7.0 · " + Build.MODEL + " · API " + Build.VERSION.SDK_INT + "\n"
              + lastRun + "\n" + meter.getText()));
      Toast.makeText(this, "Medición copiada", Toast.LENGTH_SHORT).show();
      return true;
    });
    LinearLayout benchBar=row(root);
    btn(benchBar,"INICIAR TODAS",v->configureCampaign());
    btn(benchBar,"REANUDAR",v->resumeLatest());
    btn(benchBar,"HISTORIAL",v->historyDialog());
    btn(benchBar,"EXPORTAR RESULTADOS",v->exportResults());
    campaignProgress=label(root,"AUTO BENCHMARK",13,MINT);
    recoverHistory();
    ScrollView scroll = new ScrollView(this);
    rack = new LinearLayout(this);
    rack.setOrientation(LinearLayout.VERTICAL);
    scroll.addView(rack);
    root.addView(scroll, new LinearLayout.LayoutParams(-1, 0, 1));
    label(rack, "01   Baja el volumen del dispositivo antes de probar.", 16, Color.WHITE);
    label(rack,
        "02   Elige el JSON original. Se comprueba SHA-256 y se carga en memoria sin abrir su "
            + "HTML.",
        16, Color.WHITE);
    label(rack,
        "03   Para WAMR importa el archivo ARM64 con Cargar AOT. Conecta el teclado "
            + "antes de pulsar MIDI.",
        16, Color.WHITE);
    label(rack, "El archivo queda en tu dispositivo. No se guarda una copia.", 14, MINT);
  }
  void pick(int request) {
    if(campaignActive||handle!=0)return;
    stopEngine();
    disconnect();
    Intent pick = new Intent(Intent.ACTION_OPEN_DOCUMENT)
                      .addCategory(Intent.CATEGORY_OPENABLE)
                      .setType("*/*")
                      .putExtra(Intent.EXTRA_LOCAL_ONLY, true);
    startActivityForResult(pick, request);
  }
  @Override
  protected void onActivityResult(int request, int result, Intent intent) {
    super.onActivityResult(request, result, intent);
    if(request==41){if(result==RESULT_OK&&intent!=null)writeExport(intent.getData());return;}
    if ((request != 20 && request != 21) || result != RESULT_OK || intent == null)
      return;
    Uri uri = intent.getData();
    if (request == 20) {
      data = null;
      aot = null;
      fast = false;
      rack.removeAllViews();
    }
    load.setEnabled(false);
    state.setText("Verificando SHA-256…");
    new Thread(() -> {
      try (InputStream in = getContentResolver().openInputStream(uri)) {
        ByteArrayOutputStream buf = new ByteArrayOutputStream();
        byte[] tmp = new byte[16384];
        for (int n; (n = in.read(tmp)) != -1;) {
          if (buf.size() + n > 4194304)
            throw new IOException("Tamaño");
          buf.write(tmp, 0, n);
        }
        byte[] raw = buf.toByteArray();
        StringBuilder hex = new StringBuilder();
        for (byte x : MessageDigest.getInstance("SHA-256").digest(raw))
          hex.append(String.format(Locale.ROOT, "%02x", x & 255));
        if (request == 21) {
          if (!AOT_SHA.equals(hex.toString()))
            throw new IOException("Código no admitido");
          ui.post(() -> {
            if (isDestroyed())
              return;
            load.setEnabled(true);
            aot = raw;
            fast = true;
            updateMode();
            state.setText("WAMR AOT verificado · elige la carga");
          });
          return;
        }
        if (!HASH.equals(hex.toString()))
          throw new IOException("SHA-256 distinto");
        JSONObject obj = new JSONObject(new String(raw, "UTF-8"));
        JSONArray ps = new JSONObject(obj.getString("metadata")).getJSONArray("params");
        if (ps.length() != 30)
          throw new IOException("Parámetros");
        ui.post(() -> {
          if (isDestroyed())
            return;
          load.setEnabled(true);
          try {
            buildRack(ps);
            data = raw;
            state.setText("SHA-256 correcto. Pulsa Iniciar.");
          } catch (JSONException e) {
            state.setText("Metadatos no válidos");
          }
        });
      } catch (Exception e) {
        ui.post(() -> {
          load.setEnabled(true);
          state.setText(request == 21 ? "Solo se admite el AOT ARM64 de esta versión."
                                      : "Revisa el archivo FMX y su huella.");
        });
      }
    }, "FMX-load").start();
  }
  void buildRack(JSONArray params) throws JSONException {
    rack.removeAllViews();
    LinearLayout config = row(rack);
    mode = btn(config, "Cargar AOT", v -> {
      if (handle != 0 || campaignActive)
        return;
      if (aot == null)
        pick(21);
      else {
        fast = !fast;
        updateMode();
      }
    });
    count = btn(config, "", v -> {
      if (handle == 0 && !campaignActive) {
        tracks = tracks == 32 ? 1 : tracks * 2;
        updateMode();
      }
    });
    LinearLayout testBar=row(rack);
    parallel=btn(testBar,"AUTO workers",v->{if(handle==0&&!campaignActive){requestedWorkers=requestedWorkers==8?0:requestedWorkers==0?1:requestedWorkers*2;updateMode();}});
    profileButton=btn(testBar,"OPTIMIZADO",v->{if(handle==0&&!campaignActive){schedulerProfile=(schedulerProfile+1)%3;updateMode();}});
    btn(testBar,"ESCUCHA 15 s",v->confirmAudition());
    btn(testBar,"TEST SILENCIOSO",v->{workloadMode=0;startEngine(true,true);});
    LinearLayout cycleBar=row(rack);
    cycleButton=btn(cycleBar,"CICLO CANDIDATO",v->{if(handle==0&&!campaignActive){cyclePolicy=cyclePolicy==1?0:1;updateMode();}});
    btn(cycleBar,"TEST MUSICAL SILENCIOSO",v->{if(handle==0&&!campaignActive){workloadMode=1;startEngine(true,true);}});
    updateMode();
    label(rack,
        "Test · 16 notas por pista durante 46.060 bloques. TEST SILENCIOSO mantiene DSP y Oboe activos, apaga solo salida final. Mantén cifras para copiar.",
        12, MINT);
    LinearLayout actions = row(rack);
    btn(actions, "Iniciar", v -> {
      if (owner == null)
        startEngine(false,false);
    });
    btn(actions, "Soltar 16", v -> {
      for (int i = 0; i < 16; i++)
        if (held[i])
          pad(i, false);
    });
    auto = btn(actions, "Barrido", v -> {
      if (owner == null || testing)
        return;
      sweep = !sweep;
      send(1, 0, sweep ? 1 : 0);
      auto.setText(sweep ? "Parar barrido" : "Barrido");
      if (!sweep)
        send(0, 10, values[10]);
    });
    label(rack, "NOTAS   ·   Toca para mantener o soltar", 13, MINT);
    String[] names = {"C", "C♯", "D", "D♯", "E", "F", "F♯", "G", "G♯", "A", "A♯", "B"};
    LinearLayout line = null;
    for (int i = 0; i < 16; i++) {
      final int k = i;
      if (i % 4 == 0)
        line = row(rack);
      pads[i] = btn(line, names[i % 12] + (4 + i / 12), v -> {
        if (owner != null && !testing)
          pad(k, !held[k]);
      });
    }
    label(rack, "PARÁMETROS   ·   CC 20–49", 13, MINT);
    for (int i = 0; i < 30; i++) {
      JSONObject p = params.getJSONObject(i);
      final int id = i;
      final String name = p.getString("name"), unit = p.optString("label");
      final float lo = (float) p.getDouble("min"), hi = (float) p.getDouble("max");
      final boolean step = p.getBoolean("stepped");
      final float initial = (float) p.getDouble("default");
      final int center = Math.round(1000f * (initial - lo) / (hi - lo));
      TextView title = label(rack, "", 14, Color.WHITE);
      SeekBar f = new SeekBar(this);
      sliders[i] = f;
      f.setMax(1000);
      f.setMinimumHeight(dp(40));
      rack.addView(f);
      SeekBar.OnSeekBarChangeListener change = new SeekBar.OnSeekBarChangeListener() {
        public void onStartTrackingTouch(SeekBar s) {}
        public void onStopTrackingTouch(SeekBar s) {}
        public void onProgressChanged(SeekBar s, int progress, boolean user) {
          float val = progress == center ? initial : lo + (hi - lo) * progress / 1000f;
          if (step)
            val = Math.round(val);
          title.setText(
              String.format(Locale.ROOT, "%02d    %s     %.2f %s", id + 20, name, val, unit));
          values[id] = val;
          send(0, id, val);
        }
      };
      f.setProgress(center);
      change.onProgressChanged(f, f.getProgress(), false);
      f.setOnSeekBarChangeListener(change);
    }
  }
  void pad(int i, boolean on) {
    held[i] = on;
    pads[i].setBackgroundColor(on ? MINT : PANEL);
    pads[i].setTextColor(on ? DARK : Color.WHITE);
    send(on ? 144 : 128, 60 + i, on ? 94 : 0);
  }
  void updateMode() {
    mode.setText(aot == null ? "Cargar AOT" : fast ? "WAMR AOT" : "Wasmi");
    count.setText(tracks + (tracks == 1 ? " pista" : " pistas"));
    int effective=effectiveWorkers();
    if(parallel!=null)parallel.setText(requestedWorkers==0?"AUTO workers ("+effective+")":requestedWorkers==1?"Secuencial":"Paralelo "+effective+" / "+requestedWorkers);
    if(profileButton!=null)profileButton.setText(BenchJournal.profileName(schedulerProfile));
    if(cycleButton!=null)cycleButton.setText(cyclePolicy==2?"RUTA 0.5.0":cyclePolicy==0?"CICLO REF OBSERVADO":"CICLO CANDIDATO");
    state.setText((fast ? "WAMR AOT" : "Wasmi") + " · " + tracks + " × 16 notas objetivo · " + (tracks * 16)
        + " · "+(effective==1?"Secuencial":effective+" trabajadores"));
  }
  void send(int kind, int index, float value) {
    if (owner != null && !testing && !enqueue(handle, kind, index, value)) {
      stopEngine();
      state.setText("Cola llena · audio detenido");
    }
  }
  int effectiveWorkers(){int cpu=Runtime.getRuntime().availableProcessors();int requested=requestedWorkers==0?(tracks<=4?1:2):requestedWorkers;return Math.max(1,Math.min(tracks,Math.min(requested,Math.max(1,cpu-1))));}
  void sampleThermal(){
    long now=SystemClock.elapsedRealtime();if(lastThermalSample!=0&&now-lastThermalSample<2000)return;lastThermalSample=now;
    try{
      PowerManager pm=(PowerManager)getSystemService(POWER_SERVICE);
      currentThermal=-1;currentBattery=Float.NaN;
      if(pm!=null&&Build.VERSION.SDK_INT>=29){int st=pm.getCurrentThermalStatus();currentThermal=st;if(thermalStart<0)thermalStart=st;thermalMax=Math.max(thermalMax,st);}
      if(pm!=null&&Build.VERSION.SDK_INT>=30&&now-lastThermalHeadroom>=10000){headroom=pm.getThermalHeadroom(0);lastThermalHeadroom=now;}
      Intent battery=registerReceiver(null,new IntentFilter(Intent.ACTION_BATTERY_CHANGED));
      int v=battery==null?Integer.MIN_VALUE:battery.getIntExtra(BatteryManager.EXTRA_TEMPERATURE,Integer.MIN_VALUE);
      if(v!=Integer.MIN_VALUE){float temp=v/10f;currentBattery=temp;if(Float.isNaN(batteryStart))batteryStart=temp;batteryMax=Float.isNaN(batteryMax)?temp:Math.max(batteryMax,temp);}
    }catch(RuntimeException ignored){}
  }
  String temp(float x){return Float.isNaN(x)?"N/D":String.format(Locale.ROOT,"%.1f °C",x);}
  void startEngine(boolean test,boolean silent) {
    if (!active || data == null || handle != 0 || !load.isEnabled() || exporting || (campaignActive&&!autoLaunch))
      return;
    disconnect();
    final boolean campaignRun=autoLaunch;
    final boolean auditionRun=auditionNext;auditionNext=false;auditionActive=auditionRun;
    final long auditionStart=SystemClock.elapsedRealtime();
    final long h = createSession();
    if(h==0)return;
    handle = h;
    meter.setKeepScreenOn(true);
    testing = test;silentTest=silent;thermalMax=thermalStart=-1;batteryStart=batteryMax=headroom=Float.NaN;lastThermalHeadroom=lastThermalSample=0;sampleThermal();
    final byte[] raw = data, code = fast ? aot : null;
    java.util.Arrays.fill(stats,-1);
    final int n=tracks,profile=schedulerProfile,policy=cyclePolicy==2&&!campaignRun?0:cyclePolicy,workload=test?workloadMode:0;
    final boolean capture=campaignRun&&traceMode;
    final BenchJournal sourceJournal=campaignRun?journal:null;
    final int sourceAttempt=sourceJournal==null?-1:sourceJournal.attempts()-1;
    final int workers=requestedWorkers==0&&fast&&aot!=null?BenchJournal.recommendWorkers(historyDir(),n,profile,policy,Runtime.getRuntime().availableProcessors(),deviceMetadata()):effectiveWorkers();
    owner = new Thread(() -> {
      int status;
      try {
        android.os.Process.setThreadPriority(android.os.Process.THREAD_PRIORITY_AUDIO);
        status = playNative(h, raw, code, n, test,workers,silent,profile,policy,workload,capture,auditionRun?2625:46060);
      } catch (RuntimeException ex) {
        status = 6;
      }
      try{android.os.Process.setThreadPriority(android.os.Process.THREAD_PRIORITY_DEFAULT);}catch(RuntimeException ignored){}
      // Native has returned and closed the stream: trace copying and fsync
      // now occur on this worker, never producer/callback while rendering.
      TraceFiles.Receipt pr=null,cb=null;String traceStatus=capture?"UNAVAILABLE":"DISABLED";
      if(capture&&sourceJournal!=null){
        try{byte[] bytes=traceNative(h,1);if(bytes!=null)pr=TraceFiles.save(sourceJournal.file,sourceAttempt,1,bytes);}catch(IOException|RuntimeException|OutOfMemoryError ex){traceStatus="PRODUCER_ERROR";}
        try{byte[] bytes=traceNative(h,2);if(bytes!=null)cb=TraceFiles.save(sourceJournal.file,sourceAttempt,2,bytes);}catch(IOException|RuntimeException|OutOfMemoryError ex){traceStatus="CALLBACK_ERROR";}
        if(pr!=null&&cb!=null)traceStatus="SAVED";else if(pr!=null||cb!=null)traceStatus="PARTIAL_TRACE";
      }
      final long auditionElapsed=SystemClock.elapsedRealtime()-auditionStart;
      final int result = status;final TraceFiles.Receipt producerReceipt=pr,callbackReceipt=cb;final String receiptStatus=traceStatus;
      ui.post(() -> {
        boolean wasRunning = owner != null;
        showStats();
        stopEngine();
        releaseSession(h);
        handle = 0;
        if(auditionRun){auditionActive=false;saveAudition(result,auditionElapsed);return;}
        if(campaignRun){
          if(journal!=null&&!storageFailed){try{journal.noteTrace(sourceAttempt,producerReceipt,callbackReceipt,receiptStatus);}catch(IOException ex){journalFailure(ex);return;}}
          finishCampaignAttempt(result);return;
        }
        if (!isDestroyed() && wasRunning) {
          String[] messages = {"Test completado", "Error de carga o ABI",
              "Salida 48 kHz no disponible", "Error del DSP", "Oboe no pudo iniciar",
              "Salida desconectada", "Error de audio"};
          state.setText(messages[Math.max(0,Math.min(messages.length-1,result))] + " · " + (code == null ? "Wasmi" : "WAMR") + " × " + n);
        }
      });
    }, "FM1-native");
    if (!test)
      for (int i = 0; i < 30; i++) send(0, i, values[i]);
    lastRun = (fast ? "WAMR AOT" : "Wasmi") + " × " + n
        + (test ? " · Test de " + (16 * n) + " notas objetivo" : " · Manual")+" · "+(workers==1?"Secuencial":workers+" trabajadores")+" · "+BenchJournal.profileName(profile)+" · "+(policy==2?"RUTA 0.5.0":policy==0?"CICLO REF OBSERVADO":"CICLO CANDIDATO")+" · "+(workload==1?"SECUENCIA":"STRESS")+(silent?" · SILENCIOSO":" · salida normal");
    state.setText(lastRun);
    owner.start();
    if(auditionRun)ui.postDelayed(()->{if(handle==h&&auditionActive)requestStop(h);},14500);
    ui.post(poll);
  }
  final Runnable poll = new Runnable() {
    public void run() {
      if (owner == null)
        return;
      showStats();
      if(campaignActive||(journal!=null&&"RUNNING".equals(journal.state())))recordProgress();
      ui.postDelayed(this, 500);
    }
  };
  void showStats() {
    if (handle == 0)
      return;
    snapshot(handle, stats);sampleThermal();
    long b = stats[0], div = Math.max(b, 1);
    String thermal=thermalStart<0?"N/D":thermalStart+"→pico "+thermalMax;
    String head=Float.isNaN(headroom)?"N/D":String.format(Locale.ROOT,"%.2f",headroom);
    meter.setText(String.format(Locale.ROOT,
        "%s · %d bloques · %d tarde (%.2f%%) · %d trabajadores\nMedia %d µs · p99 ≤ %s µs · máx %d µs · DSP %.1f%%\n"
        +"Última ventana ≈1 s: %s µs · %s tarde · %.1f s productor\nXRuns %s · Vacíos %d (%d frames) · Búfer %d\n"
        +"Oboe estimado %s · FIFO app %s · %d frames callback\nGates aceptados %d · voces DSP reales N/D (ABI) · bloques cero sin sumar %d%s\n"
        +"Térmico inicio→máx %s · headroom %s · batería %s→%s",
        stats[8] == 1?"AAudio":stats[8] == 2?"OpenSL":"Oboe",
        b,stats[1],100.0*stats[1]/div,stats[9],stats[3]/div,stats[16]<0?"N/D":Long.toString(stats[16]),stats[2],
        100.0*stats[3]/div/5333.333,stats[17]<0?"N/D":Long.toString(stats[17]),stats[18]<0?"N/D":Long.toString(stats[18]),stats[12]/1000000.0,
        stats[4]<0?"—":Long.toString(stats[4]),stats[5],stats[6],stats[7],
        stats[13]<0?"N/D":String.format(Locale.ROOT,"%.2f ms",stats[13]/1000.0),stats[14]<0?"N/D":String.format(Locale.ROOT,"≤ %.2f ms",stats[14]/48.0),stats[15],
        stats[10],stats[11],silentTest?" · SILENCIO FINAL":"",thermal,head,temp(batteryStart),temp(batteryMax)));
    if(stats[20]>=0){
      StringBuilder sched=new StringBuilder("\nPerfil ").append(BenchJournal.profileName((int)stats[20])).append(" · CPUs permitidas ").append(stats[36]==1?Long.toString(stats[22]):"N/D")
        .append(" · despacho ").append(stats[24]).append("µs · barrera ").append(stats[27]).append("µs · mezcla ").append(stats[30]).append("µs");
      int lanes=(int)Math.max(0,Math.min(8,stats[21]));for(int i=0;i<lanes;i++){
        int k=37+22*i;sched.append("\nW").append(i).append(": ").append(stats[k]).append(" pistas · CPU ").append(stats[k+3]).append(" · render ").append(stats[k+13]).append("µs · despertar ").append(stats[k+16]).append("µs");
        if(stats[k+1]>=0)sched.append(" · afinidad ").append(stats[k+6]==0?"OK":"errno "+stats[k+6]);
      }meter.append(sched);
      if(stats[213]>=0)meter.append("\nCiclo "+(stats[213]==2?"RUTA 0.5.0":stats[213]==0?"REF OBSERVADO":"CANDIDATO")+" · "+(stats[214]==1?"SECUENCIA":"STRESS")+" · intervalo p99 "+stats[224]+" µs · sin sueño p99 "+stats[227]+" µs · profundidad "+stats[245]+" frames · trazas "+(stats[215]==1?"ON":"OFF"));
    }
  }
  void stopEngine() {
    if (owner != null)
      requestStop(handle);
    owner = null;
    meter.setKeepScreenOn(false);
    ui.removeCallbacks(poll);
    sweep = false;
    testing = false;
    if (auto != null)
      auto.setText("Barrido");
    for (int i = 0; i < 16; i++)
      if (held[i])
        pad(i, false);
  }
  void connect() {
    disconnect();
    if (testing || campaignActive) {
      state.setText("MIDI desactivado durante el test");
      return;
    }
    if (data == null || owner == null) {
      state.setText("Primero inicia el instrumento.");
      return;
    }
    MidiManager m = (MidiManager) getSystemService(MIDI_SERVICE);
    if (m != null)
      for (MidiDeviceInfo info : m.getDevices())
        if (info.getOutputPortCount() > 0) {
          int session = midiGeneration;
          m.openDevice(info, d -> {
            if (d == null) {
              state.setText("MIDI no disponible.");
              return;
            }
            if (session != midiGeneration) {
              try {
                d.close();
              } catch (IOException ignored) {
              }
              return;
            }
            device = d;
            port = d.openOutputPort(0);
            if (port == null) {
              disconnect();
              state.setText("Puerto MIDI ocupado.");
              return;
            }
            StreamMidi stream = new StreamMidi((type, k, v) -> ui.post(() -> {
              if (session != midiGeneration || owner == null)
                return;
              if (type != 176)
                send(type, k, v);
              else if (k >= 20 && k < 50)
                sliders[k - 20].setProgress(Math.round(v * 1000f / 127));
              else if (k == 120 || k == 123) {
                stopEngine();
                state.setText("MIDI · detenido");
              }
            }));
            port.connect(new MidiReceiver() {
              @Override
              public void onSend(byte[] bytes, int off, int len, long timestamp) {
                stream.feed(bytes, off, len);
              }
            });
            state.setText("MIDI conectado   ·   puerto 0   ·   todos los canales");
          }, ui);
          return;
        }
    state.setText("No hay entrada MIDI. Conecta un controlador.");
  }
  void disconnect() {
    midiGeneration++;
    try {
      if (port != null)
        port.close();
    } catch (IOException ignored) {
    }
    try {
      if (device != null)
        device.close();
    } catch (IOException ignored) {
    }
    port = null;
    device = null;
  }
  // Auto Benchmark controller: all campaign transitions are main-thread owned.
  BenchJournal journal;
  boolean campaignActive=false, autoLaunch=false, storageFailed=false, exporting=false;
  String stopReason="";
  long coolSince=0, runStarted=0, lastSaved=0;
  BenchJournal.OverloadMonitor overloadMonitor;
  int currentThermal=-1;
  float currentBattery=Float.NaN;
  TextView campaignProgress;
  File historyDir(){return new File(getFilesDir(),"flow-benchmark-v1");}
  void showProgress(String message){
    if(campaignProgress==null)return;
    String prefix=journal==null?"AUTO BENCHMARK · WAMR AOT":String.format(Locale.ROOT,"AUTO · %d/%d (%d%%) · %s",journal.next(),journal.size(),100*journal.next()/Math.max(1,journal.size()),journal.state());
    campaignProgress.setText(prefix+"\n"+message);
  }
  void journalFailure(Exception e){
    storageFailed=true;campaignActive=false;ui.removeCallbacks(coolTick);journal=null;
    if(handle!=0)requestStop(handle);
    if(meter!=null)meter.setKeepScreenOn(false);
    showProgress("Error de almacenamiento; último checkpoint conservado. Abre Historial para recuperar. "+e.getClass().getSimpleName());
  }
  void recoverHistory(){
    try{
      for(BenchJournal j:BenchJournal.history(historyDir()))j.recover();
      showProgress("Resultados locales recuperables · importa FMX y AOT originales para reanudar.");
    }catch(Exception e){journalFailure(e);}
  }
  java.util.Map<String,String> deviceMetadata(){
    java.util.Map<String,String> m=new java.util.TreeMap<>();
    m.put("manufacturer",Build.MANUFACTURER);m.put("model",Build.MODEL);m.put("device",Build.DEVICE);
    m.put("os_release",Build.VERSION.RELEASE);m.put("api",""+Build.VERSION.SDK_INT);
    m.put("abis",java.util.Arrays.toString(Build.SUPPORTED_ABIS));m.put("processors",""+Runtime.getRuntime().availableProcessors());
    if(Build.VERSION.SDK_INT>=31)m.put("soc",Build.SOC_MANUFACTURER+" "+Build.SOC_MODEL);
    ActivityManager am=(ActivityManager)getSystemService(ACTIVITY_SERVICE);
    if(am!=null){ActivityManager.MemoryInfo mi=new ActivityManager.MemoryInfo();am.getMemoryInfo(mi);m.put("ram_total_bytes",""+mi.totalMem);m.put("ram_available_at_start_bytes",""+mi.availMem);}
    m.put("version","0.7.0");m.put("scheduler_schema","profile-v1");m.put("realtime_schema","FLC6-v1");m.put("backend","WAMR AOT");m.put("fmx_sha256",HASH);m.put("aot_sha256",AOT_SHA);
    m.put("sample_rate","48000");m.put("block_frames","256");m.put("silent_final","true");
    return m;
  }
  boolean readyCampaign(){
    if(!active||campaignActive||handle!=0||exporting||!load.isEnabled()){Toast.makeText(this,"Detén la prueba actual primero.",Toast.LENGTH_SHORT).show();return false;}
    if(data==null||aot==null){Toast.makeText(this,"Importa primero FMX y AOT ARM64 originales.",Toast.LENGTH_LONG).show();return false;}
    return true;
  }
  EditText configNumber(LinearLayout l,String title,int val){
    label(l,title,13,Color.WHITE);
    EditText e=new EditText(this);e.setInputType(android.text.InputType.TYPE_CLASS_NUMBER);e.setSingleLine(true);e.setText(""+val);l.addView(e);return e;
  }
  void confirmAudition(){
    if(!readyCampaign())return;
    if(Runtime.getRuntime().availableProcessors()<3){showProgress("Escucha SCORE-006 16/2 requiere dos workers compatibles.");return;}
    new AlertDialog.Builder(this).setTitle("Escucha voluntaria · máximo 15 s")
      .setMessage("Baja primero el volumen de la tablet. Se escuchará la secuencia SCORE-006 original de diagnóstico de 16 instancias. No se grabará audio; al finalizar podrás registrar si percibes cortes o distorsión.")
      .setNegativeButton("No escuchar",null).setPositiveButton("Escuchar a volumen bajo",(d,w)->{
        if(!readyCampaign())return;tracks=16;requestedWorkers=2;schedulerProfile=1;cyclePolicy=1;workloadMode=1;fast=true;updateMode();auditionNext=true;startEngine(true,false);if(handle==0)auditionNext=false;
      }).show();
  }
  void saveAudition(int result,long wallMs){
    try{
      File file=ListeningEvidence.create(historyDir(),deviceMetadata(),stats.clone(),result,wallMs);
      if(!active||isDestroyed()){showProgress("Escucha no evaluada · dato guardado.");return;}
      new AlertDialog.Builder(this).setTitle("¿Qué has percibido?")
        .setMessage("Esta observación es independiente del banco silencioso; no se infiere calidad acústica.")
        .setItems(new String[]{"Sin cortes percibidos","Cortes o distorsión","No evaluado"},(d,i)->{
          try{ListeningEvidence.observe(file,new String[]{"NO_CUTS_PERCEIVED","CUTS_OR_DISTORTION","NOT_EVALUATED"}[i]);showProgress("Observación de escucha guardada; se incluirá en el ZIP.");}
          catch(IOException e){showProgress("Error al guardar observación; se conserva NOT_EVALUATED.");}
        }).setNegativeButton("Cerrar sin evaluar",null).show();
    }catch(IOException e){showProgress("No se pudo guardar la evidencia de escucha.");}
  }
  void configureCampaign(){
    if(!readyCampaign())return;
    ScrollView s=new ScrollView(this);LinearLayout l=new LinearLayout(this);l.setOrientation(LinearLayout.VERTICAL);l.setPadding(dp(16),dp(8),dp(16),dp(8));s.addView(l);
    int cpu=Runtime.getRuntime().availableProcessors();
    if(cpu<3){showProgress("Final requiere dos workers compatibles (≥3 CPU visibles).");return;}
    label(l,"2 ensayos finales: 8/2 stress ruta 0.5.0 original SIN traza y 16/2 musical 0.6 candidato. Siempre silencioso, búfer original. 245 s cada uno.",14,MINT);
    CheckBox tracing=new CheckBox(this);tracing.setText("Trazas de secuencia 16/2 (opcional)");tracing.setChecked(true);l.addView(tracing);
    CheckBox stress=new CheckBox(this);stress.setText("Añadir 16/2 stress (exploratorio)");l.addView(stress);
    CheckBox explore=new CheckBox(this);explore.setText("Añadir 32/2 musical (exploratorio)");l.addView(explore);
    EditText sec=configNumber(l,"Duración objetivo (245 s para dictamen; menor = piloto)",245);
    EditText cool=configNumber(l,"Pausa mínima entre pruebas (30 s de referencia)",30);
    EditText max=configNumber(l,"Enfriamiento máximo (0–1800 s, ≥ pausa)",180);
    EditText late=configNumber(l,"Bloques tardíos máximos por ventana (%)",25);
    EditText thermal=configNumber(l,"Límite térmico Android (1–3; 3 = grave)",3);
    EditText bat=configNumber(l,"Temperatura de batería máxima (35–45 °C)",40);
    AlertDialog dialog=new AlertDialog.Builder(this).setTitle("Configurar INICIAR TODAS").setView(s).setNegativeButton("Cancelar",null).setPositiveButton("Iniciar",null).create();
    dialog.setOnShowListener(v->dialog.getButton(AlertDialog.BUTTON_POSITIVE).setOnClickListener(x->{
      try{
        BenchJournal.Config c=new BenchJournal.Config(Integer.parseInt(sec.getText().toString()),Integer.parseInt(cool.getText().toString()),Integer.parseInt(max.getText().toString()),Integer.parseInt(late.getText().toString()),Integer.parseInt(thermal.getText().toString()),Integer.parseInt(bat.getText().toString()),cpu,true,explore.isChecked(),4,true,tracing.isChecked(),false,false,true,stress.isChecked());
        journal=new BenchJournal(historyDir(),c,deviceMetadata());dialog.dismiss();resumeJournal();
      }catch(IllegalArgumentException ex){Toast.makeText(this,"Revisa los límites de configuración.",Toast.LENGTH_LONG).show();}
      catch(IOException ex){dialog.dismiss();journalFailure(ex);}
    }));dialog.show();
  }
  void resumeLatest(){
    if(!readyCampaign())return;
    try{
      for(BenchJournal j:BenchJournal.history(historyDir())){j.recover();if(!j.finished()){journal=j;resumeJournal();return;}}
      showProgress("No hay campañas pendientes. Usa INICIAR TODAS.");
    }catch(IOException ex){journalFailure(ex);}
  }
  void resumeJournal(){
    if(journal==null||journal.finished()||!readyCampaign())return;
    if(journal.cfg.cpu!=Runtime.getRuntime().availableProcessors()){
      showProgress("CPU disponibles distintas; inicia una nueva campaña para comparar con seguridad.");return;
    }
    fast=true;updateMode();storageFailed=false;campaignActive=true;stopReason="";
    coolSince=SystemClock.elapsedRealtime();meter.setKeepScreenOn(true);
    ui.removeCallbacks(coolTick);ui.post(coolTick);
  }
  final Runnable coolTick=new Runnable(){public void run(){
    if(!campaignActive||journal==null||!active||handle!=0)return;
    if(journal.finished()){campaignActive=false;meter.setKeepScreenOn(false);showProgress("Finalizada · exporta todos los resultados.");return;}
    sampleThermal();long elapsed=(SystemClock.elapsedRealtime()-coolSince)/1000;
    if(currentThermal<0&&!Float.isFinite(currentBattery)){
      try{journal.pause("THERMAL_SENSORS_UNAVAILABLE");}catch(IOException ex){journalFailure(ex);return;}
      campaignActive=false;meter.setKeepScreenOn(false);showProgress("Sin sensores térmicos disponibles · prueba autónoma pausada por seguridad.");return;
    }
    boolean hot=BenchJournal.thermalBlocked(currentThermal,currentBattery,journal.cfg);
    if(hot&&elapsed>=journal.cfg.maxCoolSeconds){
      try{journal.pause("COOLING_TIMEOUT");}catch(IOException ex){journalFailure(ex);return;}
      campaignActive=false;meter.setKeepScreenOn(false);showProgress("Enfriamiento agotado. Se conserva el progreso. Reanuda cuando baje la temperatura.");return;
    }
    if(hot||elapsed<journal.cfg.coolSeconds){
      showProgress("Enfriamiento "+elapsed+" s · térmico "+(currentThermal<0?"N/D":currentThermal)+" · batería "+temp(currentBattery));ui.postDelayed(this,2000);return;
    }
    startNext();
  }};
  void startNext(){
    if(!campaignActive||journal==null||handle!=0||!active)return;
    try{
      int[] pair=journal.cfg.matrix().get(journal.next());tracks=pair[0];requestedWorkers=pair[1];schedulerProfile=pair[2];cyclePolicy=pair.length>3?pair[3]:0;workloadMode=pair.length>4?pair[4]:0;traceMode=pair.length>5&&pair[5]==1;fast=true;updateMode();
      if(effectiveWorkers()!=requestedWorkers){journal.pause("CPU_CHANGED");campaignActive=false;meter.setKeepScreenOn(false);showProgress("CPU disponibles cambiaron. Reanuda en condiciones compatibles.");return;}
      journal.begin();stopReason="";overloadMonitor=new BenchJournal.OverloadMonitor();runStarted=lastSaved=SystemClock.elapsedRealtime();
      showProgress("Ensayo "+(journal.next()+1)+" · "+tracks+" instrumentos / "+requestedWorkers+" workers · "+BenchJournal.profileName(schedulerProfile)+" · "+(cyclePolicy==2?"RUTA 0.5.0":cyclePolicy==0?"REF OBSERVADO":"CANDIDATO")+" · "+(workloadMode==1?"MUSICAL":"STRESS")+" · SILENCIOSO");
      autoLaunch=true;try{startEngine(true,true);}finally{autoLaunch=false;}
      if(handle==0){journal.end("ERROR","SESSION_NOT_STARTED",-1,true);scheduleCooling();}
    }catch(IOException ex){journalFailure(ex);}
    catch(RuntimeException ex){try{if(handle!=0){if(owner!=null&&owner.isAlive()){stopReason="START_"+ex.getClass().getSimpleName();requestStop(handle);return;}releaseSession(handle);handle=0;owner=null;ui.removeCallbacks(poll);}if("RUNNING".equals(journal.state()))journal.end("ERROR","START_"+ex.getClass().getSimpleName(),-1,true);scheduleCooling();}catch(IOException ioe){journalFailure(ioe);}}
  }
  void scheduleCooling(){
    if(!campaignActive||journal.finished()){campaignActive=false;meter.setKeepScreenOn(false);showProgress(journal.finished()?"Finalizada · "+journal.finalAssessment()+" · exporta resultados.":"Pausada. Reanuda para continuar.");return;}
    coolSince=SystemClock.elapsedRealtime();meter.setKeepScreenOn(true);ui.removeCallbacks(coolTick);ui.post(coolTick);
  }
  void stopCampaign(String reason){
    if(!campaignActive&&!(journal!=null&&"RUNNING".equals(journal.state())))return;
    campaignActive=false;ui.removeCallbacks(coolTick);stopReason=reason;
    if(handle!=0){requestStop(handle);showStats();
      try{if(journal!=null&&"RUNNING".equals(journal.state()))journal.progress(stats,thermalStart,thermalMax,batteryStart,batteryMax,headroom);}
      catch(IOException ex){journalFailure(ex);return;}
      showProgress("Deteniendo · guardando resultado parcial…");}
    else if(journal!=null){try{if("RUNNING".equals(journal.state()))journal.end("PARTIAL",reason,-1,false);else journal.pause(reason);}catch(IOException ex){journalFailure(ex);return;}meter.setKeepScreenOn(false);showProgress("Pausada · puedes reanudar sin perder los ensayos.");}
  }
  void recordProgress(){
    if(journal==null||storageFailed||!"RUNNING".equals(journal.state())||handle==0)return;
    long now=SystemClock.elapsedRealtime();
    if(now-lastSaved>=5000){try{journal.progress(stats,thermalStart,thermalMax,batteryStart,batteryMax,headroom);lastSaved=now;}catch(IOException ex){journalFailure(ex);return;}}
    if(!stopReason.isEmpty()||!campaignActive)return;
    stopReason=BenchJournal.decision(stats,journal.cfg,currentThermal,currentBattery,overloadMonitor.observe(stats,journal.cfg),now-runStarted);
    showProgress("Ensayo "+(journal.next()+1)+" · "+tracks+" / "+requestedWorkers+" · "+Math.min(100,100*stats[0]/Math.max(1,journal.cfg.targetBlocks()))+"% · Global "+Math.min(100,(100*journal.next()+100*Math.min(stats[0],journal.cfg.targetBlocks())/Math.max(1,journal.cfg.targetBlocks()))/Math.max(1,journal.size()))+"% · SILENCIOSO"+(stopReason.isEmpty()?"":" · "+stopReason));
    if(!stopReason.isEmpty())requestStop(handle);
  }
  void finishCampaignAttempt(int result){
    if(journal==null||storageFailed)return;
    try{
      journal.progress(stats,thermalStart,thermalMax,batteryStart,batteryMax,headroom);
      String reason=stopReason;boolean advance=campaignActive&&!reason.equals("THERMAL_SENSOR_LOST");
      if(!advance)campaignActive=false;
      if(!advance){if(reason.isEmpty())reason="STOP";journal.end("PARTIAL",reason,result,false);}
      else if(result!=0){journal.end("ERROR","NATIVE_"+result+(reason.isEmpty()?"":"_"+reason),result,true);}
      else if(stats[0]>=journal.cfg.targetBlocks()&&("TARGET_REACHED".equals(reason)||reason.isEmpty()))journal.end("COMPLETE","TARGET_REACHED",result,true);
      else journal.end("PARTIAL",reason.isEmpty()?"EARLY_NATIVE_STOP":reason,result,true);
      scheduleCooling();
    }catch(IOException ex){journalFailure(ex);}
  }
  void historyDialog(){
    if(campaignActive||handle!=0||exporting){showProgress("Detén la medición para consultar o exportar el historial.");return;}
    try{
      java.util.List<BenchJournal> l=BenchJournal.history(historyDir());
      if(l.isEmpty()){Toast.makeText(this,"Aún no hay resultados.",Toast.LENGTH_SHORT).show();return;}
      String[] rows=new String[l.size()];
      for(int i=0;i<rows.length;i++){BenchJournal j=l.get(i);j.recover();rows[i]=new java.text.SimpleDateFormat("dd/MM HH:mm",Locale.ROOT).format(new java.util.Date(BenchJournal.lng(j.p,"created_utc_ms",0)))+" · "+j.state()+" · "+j.next()+"/"+j.size()+" · "+j.attempts()+" intentos";}
      new AlertDialog.Builder(this).setTitle("HISTORIAL · campañas locales").setItems(rows,(d,i)->{
        BenchJournal j=l.get(i);StringBuilder b=new StringBuilder(rows[i]);
        for(int a=0;a<j.attempts();a++)b.append("\n").append(j.get(a,"tracks")).append('/').append(j.get(a,"workers_requested")).append(" · ").append(BenchJournal.profileName((int)BenchJournal.lng(j.p,j.key(a,"profile_config"),-1))).append(" · ").append(j.get(a,"status")).append(" · ").append(j.get(a,"rt_assessment")).append(" · ").append(j.get(a,"reason")).append(" · ").append(j.get(a,"blocks")).append(" bloques");
        AlertDialog.Builder detail=new AlertDialog.Builder(this).setTitle("Resultados guardados").setMessage(b.toString()).setNegativeButton("Cerrar",null);
        if(!j.finished())detail.setPositiveButton("Reanudar",(dd,w)->{if(readyCampaign()){journal=j;resumeJournal();}});detail.show();
      }).setNegativeButton("Cerrar",null).show();
    }catch(IOException ex){journalFailure(ex);}
  }
  void exportResults(){
    if(campaignActive||handle!=0||exporting){showProgress("Pulsa STOP antes de exportar.");return;}
    Intent i=new Intent(Intent.ACTION_CREATE_DOCUMENT).addCategory(Intent.CATEGORY_OPENABLE).setType("application/zip").putExtra(Intent.EXTRA_LOCAL_ONLY,true).putExtra(Intent.EXTRA_TITLE,"FM1-FLOW-BENCHMARK-"+System.currentTimeMillis()+".zip");startActivityForResult(i,41);
  }
  void writeExport(Uri uri){
    // EXTRA_LOCAL_ONLY asks SAF to show local providers; no network permission. Refuse non-local/unknown authorities rather than offer a remote document destination.
    if(uri==null||!"com.android.externalstorage.documents".equals(uri.getAuthority())&&!"com.android.providers.downloads.documents".equals(uri.getAuthority())&&!"com.android.providers.media.documents".equals(uri.getAuthority())){
      showProgress("Destino rechazado. Selecciona almacenamiento interno/Descargas local.");return;
    }
    exporting=true;showProgress("Preparando ZIP y comprobando CRC…");
    new Thread(()->{
      File tmp=null;String result;
      try{
        tmp=File.createTempFile("bench-export-",".zip",getCacheDir());
        try(FileOutputStream out=new FileOutputStream(tmp)){BenchJournal.export(historyDir(),out);}
        try(java.util.zip.ZipFile z=new java.util.zip.ZipFile(tmp)){
          java.util.Enumeration<? extends java.util.zip.ZipEntry> en=z.entries();byte[] buf=new byte[8192];
          while(en.hasMoreElements()){
            java.util.zip.ZipEntry e=en.nextElement();java.util.zip.CRC32 crc=new java.util.zip.CRC32();
            try(InputStream in=z.getInputStream(e)){for(int n;(n=in.read(buf))!=-1;)crc.update(buf,0,n);}
            if(crc.getValue()!=e.getCrc())throw new IOException("CRC");
          }
        }
        try(InputStream in=new FileInputStream(tmp);OutputStream out=getContentResolver().openOutputStream(uri,"w")){
          if(out==null)throw new IOException("No se pudo abrir destino");
          byte[] buf=new byte[8192];for(int n;(n=in.read(buf))!=-1;)out.write(buf,0,n);out.flush();
        }
        result="ZIP exportado a almacenamiento local · CSV, JSON, HTML, metadatos y trazas.";
      }catch(IOException ex){result="Error de exportación. Historial original intacto; elimina el ZIP incompleto si existe.";}
      finally{if(tmp!=null)tmp.delete();}
      final String done=result;ui.post(()->{exporting=false;showProgress(done);});
    },"FM1-export").start();
  }

  @Override
  protected void onResume() {
    super.onResume();
    active = true;
  }
  @Override
  protected void onPause() {
    active = false;
    if(campaignActive||(journal!=null&&"RUNNING".equals(journal.state())))stopCampaign("ACTIVITY_PAUSE");else stopEngine();
    disconnect();
    if (data != null && !campaignActive)
      state.setText("En pausa. Pulsa Iniciar.");
    super.onPause();
  }
}
