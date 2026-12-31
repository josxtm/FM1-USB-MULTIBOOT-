package org.fm1.flowlab;

import android.app.*;
import android.content.*;
import android.graphics.Color;
import android.media.*;
import android.media.midi.*;
import android.net.Uri;
import android.os.*;
import android.view.*;
import android.widget.*;
import java.io.*;
import java.security.MessageDigest;
import java.util.Locale;
import java.util.concurrent.ArrayBlockingQueue;
import org.json.*;

public final class Lab extends Activity {
  static {
    System.loadLibrary("flow");
  }
  private static native long openSynth(byte[] data);
  private static native void closeSynth(long h);
  private static native int event(long h, int type, int id, float v);
  private static native int render(long h, float[] pcm);
  static final String HASH = "b3be5876d7417a52ddba7a2691b94f1a7a0922fde2f205e704c1c975433671bb";
  static final int MINT = 0xff70f5c1, DARK = 0xff111820, PANEL = 0xff233140;
  final Handler ui = new Handler(Looper.getMainLooper());
  ArrayBlockingQueue<Change> queue = new ArrayBlockingQueue<>(512);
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
  static final class Change {
    final int type, id;
    final float value;
    Change(int t, int i, float v) {
      type = t;
      id = i;
      value = v;
    }
  }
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
    label(root, "FM1   /   FLOW LAB     ·     0.2.0", 15, MINT);
    label(root, "SYNTH LAB", 27, Color.WHITE);
    state = label(root, "Abre FM1_SYNTH_LAB_v1.fmx.json desde el dispositivo.", 14, Color.WHITE);
    LinearLayout bar = row(root);
    load = btn(bar, "Abrir FMX", v -> {
      stopEngine();
      disconnect();
      Intent pick = new Intent(Intent.ACTION_OPEN_DOCUMENT)
                        .addCategory(Intent.CATEGORY_OPENABLE)
                        .setType("*/*")
                        .putExtra(Intent.EXTRA_LOCAL_ONLY, true);
      startActivityForResult(pick, 20);
    });
    midi = btn(bar, "MIDI", v -> connect());
    btn(bar, "Silenciar", v -> {
      stopEngine();
      state.setText("Detenido. Toca Iniciar para volver.");
    });
    meter = label(root, "48 kHz   /   256 frames   /   estéreo   /   Wasmi", 13, MINT);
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
        "03   Activa las notas con un toque y suéltalas con otro. Conecta un controlador MIDI "
        + "antes de pulsar MIDI.",
        16, Color.WHITE);
    label(rack, "El archivo queda en tu dispositivo. No se guarda una copia.", 14, MINT);
  }
  @Override
  protected void onActivityResult(int request, int result, Intent intent) {
    super.onActivityResult(request, result, intent);
    if (request != 20 || result != RESULT_OK || intent == null)
      return;
    Uri uri = intent.getData();
    data = null;
    load.setEnabled(false);
    rack.removeAllViews();
    state.setText("Verificando FMX…");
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
          state.setText("Revisa el JSON original y su huella.");
        });
      }
    }, "FMX-load").start();
  }
  void buildRack(JSONArray params) throws JSONException {
    rack.removeAllViews();
    LinearLayout actions = row(rack);
    btn(actions, "Iniciar", v -> {
      if (owner == null)
        startEngine();
    });
    btn(actions, "Soltar 16", v -> {
      for (int i = 0; i < 16; i++)
        if (held[i])
          pad(i, false);
    });
    auto = btn(actions, "Barrido", v -> {
      if (owner == null)
        return;
      sweep = !sweep;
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
        if (owner != null)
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
  void send(int kind, int index, float value) {
    if (owner != null && !queue.offer(new Change(kind, index, value))) {
      stopEngine();
      state.setText("Cola llena. Audio detenido.");
    }
  }
  void startEngine() {
    if (!active || data == null)
      return;
    stopEngine();
    byte[] raw = data;
    ArrayBlockingQueue<Change> events = new ArrayBlockingQueue<>(512);
    queue = events;
    owner = new Thread(() -> play(raw, events), "FM1-Audio");
    state.setText("Inicializando Wasmi…");
    for (int i = 0; i < 30; i++) {
      send(0, i, values[i]);
    }
    owner.start();
  }
  void stopEngine() {
    owner = null;
    queue.clear();
    sweep = false;
    if (auto != null)
      auto.setText("Barrido");
    for (int i = 0; i < 16; i++)
      if (held[i])
        pad(i, false);
    meter.setText("48 kHz   /   256 frames   /   estéreo   /   Wasmi");
  }
  void play(byte[] raw, ArrayBlockingQueue<Change> events) {
    Thread me = Thread.currentThread();
    long h = 0;
    AudioTrack track = null;
    try {
      h = openSynth(raw);
      if (h == 0)
        throw new IllegalStateException("FMX ABI 1");
      int mask = AudioFormat.CHANNEL_OUT_STEREO, enc = AudioFormat.ENCODING_PCM_FLOAT;
      int min = AudioTrack.getMinBufferSize(48000, mask, enc);
      if (min <= 0)
        throw new IllegalStateException("Formato no disponible");
      track = new AudioTrack.Builder()
                  .setAudioAttributes(new AudioAttributes.Builder()
                                          .setUsage(AudioAttributes.USAGE_MEDIA)
                                          .setContentType(AudioAttributes.CONTENT_TYPE_MUSIC)
                                          .build())
                  .setAudioFormat(new AudioFormat.Builder()
                                      .setSampleRate(48000)
                                      .setEncoding(enc)
                                      .setChannelMask(mask)
                                      .build())
                  .setBufferSizeInBytes(Math.max(8192, min * 2))
                  .setTransferMode(AudioTrack.MODE_STREAM)
                  .build();
      if (me != owner)
        return;
      android.os.Process.setThreadPriority(android.os.Process.THREAD_PRIORITY_AUDIO);
      track.play();
      ui.post(() -> {
        if (me == owner)
          state.setText("Activo   ·   30 parámetros   ·   16 voces");
      });
      float[] pcm = new float[512];
      long blocks = 0, late = 0, max = 0;
      while (owner == me) {
        long begin = System.nanoTime();
        for (int j = 0; j < 64; j++) {
          Change c = events.poll();
          if (c == null)
            break;
          if (event(h, c.type, c.id, c.value) != 0)
            throw new IllegalStateException("MIDI / parámetro");
        }
        if (sweep && event(h, 0, 10, 4200f + 4000f * (float) Math.sin(blocks * 0.00838)) != 0)
          throw new IllegalStateException("Automatización");
        if (render(h, pcm) != 256)
          throw new IllegalStateException("DSP");
        long dt = System.nanoTime() - begin;
        if (dt > 5333333)
          late++;
        max = Math.max(max, dt);
        for (int j = 0; j < 512; j++) pcm[j] = .32f * Math.max(-1f, Math.min(1f, pcm[j]));
        for (int off = 0; off < 512 && owner == me;) {
          int n = track.write(pcm, off, 512 - off, AudioTrack.WRITE_BLOCKING);
          if (n <= 0)
            throw new IllegalStateException("AudioTrack");
          off += n;
        }
        if (++blocks % 188 == 0) {
          String info = blocks + " bloques  ·  " + late + " tarde  ·  " + track.getUnderrunCount()
              + " cortes  ·  máx " + max / 1000 + " µs";
          ui.post(() -> {
            if (me == owner)
              meter.setText(info);
          });
        }
      }
    } catch (Exception ex) {
      ui.post(() -> {
        if (me == owner) {
          stopEngine();
          state.setText("Audio detenido · " + ex.getMessage());
        }
      });
    } finally {
      if (track != null)
        track.release();
      if (h != 0)
        closeSynth(h);
    }
  }
  void connect() {
    disconnect();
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
