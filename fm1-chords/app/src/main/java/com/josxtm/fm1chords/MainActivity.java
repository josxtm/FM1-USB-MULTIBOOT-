package com.josxtm.fm1chords;

import android.app.*;
import android.graphics.*;
import android.media.*;
import android.os.*;
import android.view.*;
import android.widget.*;
import com.josxtm.fm1chords.HarmonicTransitionEngine.Profile;
import java.util.concurrent.*;

public final class MainActivity extends Activity {
  private static final int MINT = 0xff7ee8d7, DARK = 0xff090b12;
  private final ExecutorService worker = Executors.newSingleThreadExecutor();
  private Future<?> job;
  private Flow view;
  private Button settings, play, regenerate;
  private CheckBox loop;
  private Chord first = new Chord(0, 0), last = new Chord(9, 1);
  private int count = 2, bpm = 80, generation;
  private Profile profile = Profile.HARMONIC;
  private long seed = 5;
  private Timeline timeline;
  private AudioTrack audio;
  private PlaybackClock clock;
  private int offset;
  private long anchor;
  private boolean foreground, playing;

  private int dp(int n) {
    return Math.round(n * getResources().getDisplayMetrics().density);
  }

  private LinearLayout row() {
    return new LinearLayout(this);
  }

  private LinearLayout column() {
    LinearLayout l = row();
    l.setOrientation(LinearLayout.VERTICAL);
    return l;
  }

  private void add(LinearLayout l, View child, float weight) {
    l.addView(child, new LinearLayout.LayoutParams(0, dp(48), weight));
  }

  private Button button(String label, Runnable action) {
    Button b = new Button(this);
    b.setText(label);
    b.setTextSize(13);
    b.setAllCaps(false);
    b.setTextColor(MINT);
    b.setPadding(0, 0, 0, 0);
    b.setBackgroundColor(0xff172335);
    b.setOnClickListener(v -> action.run());
    return b;
  }

  @Override
  public void onCreate(Bundle b) {
    super.onCreate(b);
    getWindow().getDecorView().setSystemUiVisibility(5894);
    LinearLayout layout = column(), top = row(), bottom = row();
    layout.setBackgroundColor(DARK);
    settings = button("", this::configure);
    add(top, settings, 2);
    regenerate =
        button(
            "REGENERAR",
            () -> {
              seed++;
              load(true);
            });
    add(top, regenerate, 1);
    layout.addView(top);
    view = new Flow();
    layout.addView(view, new LinearLayout.LayoutParams(-1, 0, 1));
    play = button("▶ Reproducir", this::toggle);
    add(bottom, play, 1.4f);
    add(bottom, button("Reiniciar", () -> seek(0)), 1);
    loop = new CheckBox(this);
    loop.setText("Bucle");
    loop.setTextSize(14);
    add(bottom, loop, 1);
    layout.addView(bottom);
    setContentView(layout);
    if (b != null) {
      first = new Chord(b.getInt("a"), b.getInt("b"));
      last = new Chord(b.getInt("c"), b.getInt("d"));
      profile = Profile.values()[b.getInt("profile")];
      count = b.getInt("count");
      bpm = b.getInt("tempo");
      seed = b.getLong("seed");
      loop.setChecked(b.getBoolean("loop"));
    }
    load(false, b == null ? null : b.getIntArray("route"), b == null ? 0 : b.getInt("frame"));
  }

  @Override
  protected void onSaveInstanceState(Bundle b) {
    super.onSaveInstanceState(b);
    if (timeline != null) {
      int[] route = new int[timeline.chords.length];
      for (int i = 0; i < route.length; i++)
        route[i] = timeline.chords[i].root * 17 + timeline.chords[i].type;
      b.putIntArray("route", route);
      b.putInt("frame", frame());
    }
    b.putInt("a", first.root);
    b.putInt("b", first.type);
    b.putInt("c", last.root);
    b.putInt("d", last.type);
    b.putInt("profile", profile.ordinal());
    b.putInt("count", count);
    b.putInt("tempo", bpm);
    b.putLong("seed", seed);
    b.putBoolean("loop", loop.isChecked());
  }

  @Override
  protected void onResume() {
    super.onResume();
    foreground = true;
  }

  @Override
  protected void onPause() {
    foreground = false;
    pause();
    super.onPause();
  }

  @Override
  protected void onDestroy() {
    generation++;
    worker.shutdownNow();
    release();
    super.onDestroy();
  }

  private Spinner picker(Object[] items, int selected) {
    Spinner s = new Spinner(this);
    ArrayAdapter<Object> adapter =
        new ArrayAdapter<>(this, android.R.layout.simple_spinner_item, items);
    adapter.setDropDownViewResource(android.R.layout.simple_spinner_dropdown_item);
    s.setAdapter(adapter);
    s.setSelection(selected);
    return s;
  }

  private TextView label(String name) {
    TextView t = new TextView(this);
    t.setText(name);
    t.setTextSize(15);
    t.setTextColor(MINT);
    t.setGravity(Gravity.CENTER_VERTICAL);
    return t;
  }

  private Spinner[] chordPicker(LinearLayout form, String name, Chord chord) {
    LinearLayout r = row();
    String[] types = Chord.TYPES.clone();
    for (int i = 1; i < types.length; i++) types[i] = Chord.SUFFIX[i] + " · " + types[i];
    Spinner root = picker(Chord.ROOTS, chord.root), type = picker(types, chord.type);
    add(r, label(name), .9f);
    add(r, root, 1.2f);
    add(r, type, 2.4f);
    form.addView(r);
    return new Spinner[] {root, type};
  }

  private Chord read(Spinner[] pair) {
    return new Chord(pair[0].getSelectedItemPosition(), pair[1].getSelectedItemPosition());
  }

  private void configure() {
    LinearLayout form = column();
    form.setPadding(dp(12), dp(10), dp(12), 0);
    Spinner[] a = chordPicker(form, "Inicio", first), b = chordPicker(form, "Final", last);
    LinearLayout r = row();
    String[] options = new String[18];
    options[0] = "AUTO";
    for (int i = 1; i < 18; i++) options[i] = String.valueOf(i - 1);
    Spinner n = picker(options, count + 1), style = picker(Profile.values(), profile.ordinal());
    add(r, label("Intermedios"), 1);
    add(r, n, 1);
    form.addView(r);
    LinearLayout styles = row();
    add(styles, label("Perfil"), 1);
    add(styles, style, 2.6f);
    form.addView(styles);
    TextView tempo = label(bpm + " BPM");
    form.addView(tempo);
    SeekBar speed = new SeekBar(this);
    speed.setMax(160);
    speed.setProgress(bpm - 40);
    speed.setOnSeekBarChangeListener(
        new SeekBar.OnSeekBarChangeListener() {
          public void onProgressChanged(SeekBar s, int i, boolean user) {
            tempo.setText((40 + i) + " BPM");
          }

          public void onStartTrackingTouch(SeekBar s) {}

          public void onStopTrackingTouch(SeekBar s) {}
        });
    form.addView(speed, -1, dp(48));
    ScrollView scroll = new ScrollView(this);
    scroll.addView(form);
    AlertDialog dialog =
        new AlertDialog.Builder(this)
            .setTitle("Transición")
            .setView(scroll)
            .setNegativeButton("Cancelar", null)
            .setPositiveButton(
                "GENERAR",
                (d, w) -> {
                  first = read(a);
                  last = read(b);
                  count = n.getSelectedItemPosition() - 1;
                  profile = (Profile) style.getSelectedItem();
                  bpm = speed.getProgress() + 40;
                  seed = 5;
                  load(false);
                })
            .show();
    dialog
        .getWindow()
        .setLayout(Math.min(dp(500), getResources().getDisplayMetrics().widthPixels), -2);
  }

  private void release() {
    if (audio != null) {
      audio.release();
      audio = null;
    }
  }

  private void load(boolean alternative) {
    load(alternative, null, 0);
  }

  private void load(boolean alternative, int[] route, int savedFrame) {
    boolean resume = playing;
    pause();
    release();
    if (job != null) job.cancel(true);
    int token = ++generation;
    Chord[] avoid = alternative && timeline != null ? timeline.chords : null;
    timeline = null;
    offset = 0;
    settings.setText("Configurar   " + first.name() + " → " + last.name() + "  ▾");
    regenerate.setEnabled(false);
    play.setEnabled(false);
    play.setText("Preparando…");
    view.invalidate();
    Chord a = first, b = last;
    int n = count, tempo = bpm;
    long key = seed;
    Profile style = profile;
    job =
        worker.submit(
            () -> {
              Chord[] sequence;
              if (route != null) {
                sequence = new Chord[route.length];
                for (int i = 0; i < route.length; i++)
                  sequence[i] = new Chord(route[i] / 17, route[i] % 17);
              } else sequence = new HarmonicTransitionEngine().generate(a, b, n, style, key, avoid);
              Timeline built = new Timeline(sequence, tempo);
              short[] pcm = built.render();
              runOnUiThread(
                  () -> {
                    if (token != generation) return;
                    timeline = built;
                    offset = savedFrame;
                    clock = new PlaybackClock(Timeline.RATE, built.length);
                    try {
                      audio =
                          new AudioTrack(
                              AudioManager.STREAM_MUSIC,
                              Timeline.RATE,
                              AudioFormat.CHANNEL_OUT_MONO,
                              AudioFormat.ENCODING_PCM_16BIT,
                              pcm.length * 2,
                              AudioTrack.MODE_STATIC);
                      if (audio.write(pcm, 0, pcm.length) != pcm.length
                          || audio.getState() != AudioTrack.STATE_INITIALIZED) release();
                    } catch (RuntimeException failure) {
                      release();
                    }
                    regenerate.setEnabled(n != 0);
                    regenerate.setAlpha(n == 0 ? .4f : 1);
                    play.setEnabled(true);
                    play.setText("▶ Reproducir");
                    if (resume && foreground) start();
                    view.invalidate();
                  });
            });
  }

  private int frame() {
    if (!playing) return offset;
    if (audio != null) return (int) clock.frame(audio.getPlaybackHeadPosition());
    return (int)
        Math.min(
            timeline.length,
            offset + (SystemClock.elapsedRealtime() - anchor) * Timeline.RATE / 1000);
  }

  private void pause() {
    if (!playing) return;
    if (audio != null)
      try {
        audio.pause();
      } catch (IllegalStateException failure) {
        release();
      }
    offset = frame();
    playing = false;
    play.setText("▶ Reproducir");
    view.invalidate();
  }

  private void start() {
    if (!foreground || timeline == null) return;
    if (offset >= timeline.length) offset = 0;
    if (audio != null)
      try {
        if (audio.setPlaybackHeadPosition(offset) != AudioTrack.SUCCESS)
          throw new IllegalStateException();
        clock.start(offset, audio.getPlaybackHeadPosition());
        audio.play();
      } catch (IllegalStateException failure) {
        release();
      }
    anchor = SystemClock.elapsedRealtime();
    playing = true;
    play.setText("Ⅱ  Pausa");
    view.invalidate();
  }

  private void toggle() {
    if (playing) pause();
    else start();
  }

  private void seek(int target) {
    boolean resume = playing;
    pause();
    offset = target;
    if (resume) start();
    view.invalidate();
  }

  private final class Flow extends View {
    private final Paint p = new Paint(3);
    private final int[] colors = {
      0xff75caff, 0xff819cff, 0xffd986ff, 0xffff7295, 0xffffae63, 0xffffd859, 0xff66e9d8, 0xff79dcff
    };
    private final Path path = new Path();

    Flow() {
      super(MainActivity.this);
      setLayerType(View.LAYER_TYPE_SOFTWARE, null);
      setContentDescription("FM1 CHORDS · Toca para reproducir o pausar");
    }

    private void line(Canvas c, float x1, float y1, float x2, float y2, int color, float width) {
      p.setColor(color);
      p.setStrokeWidth(width);
      p.setStyle(Paint.Style.STROKE);
      c.drawLine(x1, y1, x2, y2, p);
      p.setStyle(Paint.Style.FILL);
    }

    private void text(Canvas c, String s, float x, float y, float size, int color, boolean bold) {
      p.setColor(color);
      p.setTypeface(
          bold
              ? Typeface.create("sans-serif", Typeface.BOLD)
              : Typeface.create("sans-serif", Typeface.NORMAL));
      p.setTextAlign(Paint.Align.CENTER);
      p.setTextSize(size);
      c.drawText(s, x, y, p);
    }

    private boolean black(int n) {
      int pc = n % 12;
      return pc == 1 || pc == 3 || pc == 6 || pc == 8 || pc == 10;
    }

    private void rect(Canvas c, float l, float t, float r, float b, int col, float rad) {
      p.setColor(col);
      c.drawRoundRect(l, t, r, b, rad, rad, p);
    }

    private void keyboard(Canvas c, int st) {
      int[] active = new int[128];
      for (int i = 0; i < 5; i++) active[timeline.voices[st][i]] = colors[i];
      float step = 343f / 27;
      int white = 0;
      for (int n = 28; n <= 72; n++) {
        if (black(n)) continue;
        float xx = 19 + white++ * step;
        int col = active[n];
        if (col != 0) p.setShadowLayer(5, 0, 0, col);
        rect(c, xx, 389, xx + step - 1, 441, col == 0 ? 0xff191e2a : col, 1.8f);
        p.clearShadowLayer();
      }
      white = 0;
      for (int n = 28; n <= 72; n++) {
        if (!black(n)) {
          white++;
          continue;
        }
        float xx = 19 + white * step - step * .32f;
        int col = active[n];
        if (col != 0) p.setShadowLayer(5, 0, 0, col);
        rect(c, xx, 389, xx + step * .64f, 421, col == 0 ? 0xff070a11 : col, 1.8f);
        p.clearShadowLayer();
      }
    }

    private float y(int pitch) {
      return 249 - (pitch - 54) * 6;
    }

    private void paths(Canvas c, float beat, boolean past) {
      c.save();
      c.clipRect(past ? 0 : 138, 125, past ? 138 : 384, 374);
      for (int v = 0; v < 5; v++) {
        path.reset();
        for (int i = 0; i < timeline.voices.length; i++) {
          int pitch = timeline.voices[i][v];
          if (pitch == 0) continue;
          float x = 138 + (i - beat) * 96;
          int next = i + 1 < timeline.voices.length ? timeline.voices[i + 1][v] : 0;
          path.moveTo(x, y(pitch));
          path.lineTo(x + (next == 0 ? 96 : 62), y(pitch));
          if (next != 0)
            path.cubicTo(x + 62 + 34f / 3, y(pitch), x + 96 - 34f / 3, y(next), x + 96, y(next));
        }
        p.setStyle(Paint.Style.STROKE);
        p.setStrokeWidth(past ? 2 : 1.4f);
        p.setColor(colors[v]);
        if (past) p.setShadowLayer(5, 0, 0, colors[v]);
        else p.setAlpha(110);
        c.drawPath(path, p);
        p.clearShadowLayer();
        p.setStyle(Paint.Style.FILL);
      }
      c.restore();
    }

    private float scale() {
      return Math.min(getWidth() / 384f, getHeight() / 508f);
    }

    @Override
    protected void onDraw(Canvas c) {
      super.onDraw(c);
      c.drawColor(DARK);
      if (timeline == null) return;
      int now = frame();
      if (playing && now >= timeline.length) {
        pause();
        if (loop.isChecked()) {
          offset = 0;
          start();
          now = 0;
        }
      }
      int st = timeline.stage(now), total = timeline.chords.length;
      float beat =
          st
              + (now - timeline.frames[st])
                  / (float) (timeline.frames[st + 1] - timeline.frames[st]);
      float sc = scale();
      c.save();
      c.translate((getWidth() - 384 * sc) / 2, (getHeight() - 508 * sc) / 2);
      c.scale(sc, sc);
      p.setShader(new RadialGradient(150, 255, 310, 0xff202438, 0xff0a0d15, Shader.TileMode.CLAMP));
      c.drawRect(0, 0, 384, 508, p);
      p.setShader(null);
      text(
          c,
          "F M 1   C H O R D S    /    " + profile + "    ·    " + bpm + " BPM",
          192,
          22,
          13,
          MINT,
          true);
      Chord active = timeline.chords[st];
      text(c, active.name(), 192, 66, 38, 0xfff0f3ff, true);
      text(c, active.notes(), 192, 90, 16, 0xffc7cfdf, false);
      for (int n = 34; n <= 72; n += 2) line(c, 0, y(n), 384, y(n), 0x293d587c, .7f);
      for (int i = 0; i < total; i++) {
        float x = 138 + (i - beat) * 96;
        line(c, x, 126, x, 374, 0x35485870, .8f);
        text(c, timeline.chords[i].name(), x, 117, 14, i == st ? MINT : 0xffa5adc1, true);
      }
      line(c, 138, 126, 138, 374, 0x996b7895, 1);
      paths(c, beat, true);
      paths(c, beat, false);
      for (int v = 0; v < 5; v++) {
        int pitch = timeline.voices[st][v];
        if (pitch == 0) continue;
        float yy = y(pitch);
        if (st + 1 < total && timeline.voices[st + 1][v] != 0) {
          float f = Math.max(0, ((beat - st) * 96 - 62) / 34);
          yy += (y(timeline.voices[st + 1][v]) - yy) * f * f * (3 - 2 * f);
        }
        p.setColor(colors[v]);
        p.setShadowLayer(7, 0, 0, colors[v]);
        c.drawCircle(138, yy, 5, p);
        p.clearShadowLayer();
        p.setColor(Color.WHITE);
        c.drawCircle(138, yy, 2, p);
      }
      keyboard(c, st);
      line(c, 19, 460, 362, 460, 0xff32394e, 3);
      line(c, 19, 460, 19 + 343f * now / timeline.length, 460, MINT, 3);
      String position =
          st == 0
              ? "Inicio"
              : st == total - 1 ? "Final" : "Intermedio " + st + " de " + (total - 2);
      text(
          c,
          position + "    ·    " + (st + 1) + " / " + total + (audio == null ? "   SIN AUDIO" : ""),
          192,
          492,
          15,
          0xffcad3e2,
          true);
      c.restore();
      if (playing) postInvalidateOnAnimation();
    }

    @Override
    public boolean onTouchEvent(MotionEvent e) {
      if (e.getAction() != MotionEvent.ACTION_UP || timeline == null) return true;
      float sc = scale(),
          yy = (e.getY() - getHeight() / 2f) / sc + 254,
          xx = (e.getX() - getWidth() / 2f) / sc + 192;
      if (Math.abs(yy - 460) < 18)
        seek((int) (Math.min(1, Math.max(0, (xx - 19) / 343)) * timeline.length));
      else performClick();
      return true;
    }

    @Override
    public boolean performClick() {
      super.performClick();
      toggle();
      return true;
    }
  }
}
