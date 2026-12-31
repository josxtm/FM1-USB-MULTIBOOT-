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
  private static native int playNative(long h, byte[] raw, byte[] code, int tracks, boolean test, int workers, boolean silent);
  private static native void snapshot(long h, long[] stats);
  static final String AOT_SHA = "4134df0ffa347221c7d731f4956f21b0ea599791d8945b4889e4388e69e8505c";
  long handle;
  final long[] stats = new long[19];
  byte[] aot;
  String lastRun = "Sin prueba";
  int tracks = 1, requestedWorkers = 1;
  int thermalMax=-1,thermalStart=-1;float batteryStart=Float.NaN,batteryMax=Float.NaN,headroom=Float.NaN;long lastThermalHeadroom=0,lastThermalSample=0;
  boolean silentTest=false;
  boolean fast = false, testing = false;
  Button mode, count, parallel;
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
    label(root, "FM1   /   FLOW LAB     ·     0.4.0", 15, MINT);
    label(root, "SYNTH LAB", 23, Color.WHITE);
    state = label(root, "Abre FM1_SYNTH_LAB_v1.fmx.json desde el dispositivo.", 14, Color.WHITE);
    LinearLayout bar = row(root);
    load = btn(bar, "Abrir FMX", v -> pick(20));
    midi = btn(bar, "MIDI", v -> connect());
    btn(bar, "STOP", v -> {
      stopEngine();
      state.setText("Detenido. Toca Iniciar para volver.");
    });
    meter = label(root, "48 kHz   /   256 tramas   /   Oboe   /   ARM64", 13, MINT);
    meter.setOnLongClickListener(v -> {
      ClipboardManager clipboard = (ClipboardManager) getSystemService(CLIPBOARD_SERVICE);
      if (clipboard == null)
        return false;
      clipboard.setPrimaryClip(ClipData.newPlainText("FM1 Flow Lab",
          "FM1-FLOW-LAB-003 0.4.0 · " + Build.MODEL + " · API " + Build.VERSION.SDK_INT + "\n"
              + lastRun + "\n" + meter.getText()));
      Toast.makeText(this, "Medición copiada", Toast.LENGTH_SHORT).show();
      return true;
    });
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
      if (handle != 0)
        return;
      if (aot == null)
        pick(21);
      else {
        fast = !fast;
        updateMode();
      }
    });
    count = btn(config, "", v -> {
      if (handle == 0) {
        tracks = tracks == 32 ? 1 : tracks * 2;
        updateMode();
      }
    });
    LinearLayout testBar=row(rack);
    parallel=btn(testBar,"Secuencial",v->{if(handle==0){requestedWorkers=requestedWorkers==8?1:requestedWorkers*2;updateMode();}});
    btn(testBar,"Test ×16",v->startEngine(true,false));
    btn(testBar,"TEST SILENCIOSO",v->startEngine(true,true));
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
    if(parallel!=null)parallel.setText(requestedWorkers==1?"Secuencial":"Paralelo "+effective+" / "+requestedWorkers);
    state.setText((fast ? "WAMR AOT" : "Wasmi") + " · " + tracks + " × 16 notas objetivo · " + (tracks * 16)
        + " · "+(effective==1?"Secuencial":effective+" trabajadores"));
  }
  void send(int kind, int index, float value) {
    if (owner != null && !testing && !enqueue(handle, kind, index, value)) {
      stopEngine();
      state.setText("Cola llena · audio detenido");
    }
  }
  int effectiveWorkers(){int cpu=Runtime.getRuntime().availableProcessors();return Math.max(1,Math.min(tracks,Math.min(requestedWorkers,Math.max(1,cpu-1))));}
  void sampleThermal(){
    long now=SystemClock.elapsedRealtime();if(lastThermalSample!=0&&now-lastThermalSample<2000)return;lastThermalSample=now;
    try{
      PowerManager pm=(PowerManager)getSystemService(POWER_SERVICE);
      if(pm!=null&&Build.VERSION.SDK_INT>=29){int st=pm.getCurrentThermalStatus();if(thermalStart<0)thermalStart=st;thermalMax=Math.max(thermalMax,st);}
      if(pm!=null&&Build.VERSION.SDK_INT>=30&&now-lastThermalHeadroom>=10000){headroom=pm.getThermalHeadroom(0);lastThermalHeadroom=now;}
      Intent battery=registerReceiver(null,new IntentFilter(Intent.ACTION_BATTERY_CHANGED));
      int v=battery==null?Integer.MIN_VALUE:battery.getIntExtra(BatteryManager.EXTRA_TEMPERATURE,Integer.MIN_VALUE);
      if(v!=Integer.MIN_VALUE){float temp=v/10f;if(Float.isNaN(batteryStart))batteryStart=temp;batteryMax=Float.isNaN(batteryMax)?temp:Math.max(batteryMax,temp);}
    }catch(RuntimeException ignored){}
  }
  String temp(float x){return Float.isNaN(x)?"N/D":String.format(Locale.ROOT,"%.1f °C",x);}
  void startEngine(boolean test,boolean silent) {
    if (!active || data == null || handle != 0 || !load.isEnabled())
      return;
    disconnect();
    final long h = createSession();
    handle = h;
    meter.setKeepScreenOn(true);
    testing = test;silentTest=silent;thermalMax=thermalStart=-1;batteryStart=batteryMax=headroom=Float.NaN;lastThermalHeadroom=lastThermalSample=0;sampleThermal();
    final byte[] raw = data, code = fast ? aot : null;
    final int n = tracks,workers=effectiveWorkers();
    owner = new Thread(() -> {
      int status;
      try {
        android.os.Process.setThreadPriority(android.os.Process.THREAD_PRIORITY_AUDIO);
        status = playNative(h, raw, code, n, test,workers,silent);
      } catch (RuntimeException ex) {
        status = 6;
      }
      final int result = status;
      ui.post(() -> {
        boolean wasRunning = owner != null;
        showStats();
        stopEngine();
        releaseSession(h);
        handle = 0;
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
        + (test ? " · Test de " + (16 * n) + " notas objetivo" : " · Manual")+" · "+(workers==1?"Secuencial":workers+" trabajadores")+(silent?" · SILENCIOSO":" · salida normal");
    state.setText(lastRun);
    owner.start();
    ui.post(poll);
  }
  final Runnable poll = new Runnable() {
    public void run() {
      if (owner == null)
        return;
      showStats();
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
    if (testing) {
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
  @Override
  protected void onResume() {
    super.onResume();
    active = true;
  }
  @Override
  protected void onPause() {
    active = false;
    stopEngine();
    disconnect();
    if (data != null)
      state.setText("En pausa. Pulsa Iniciar.");
    super.onPause();
  }
}
