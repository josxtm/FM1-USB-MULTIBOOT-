// SPDX-License-Identifier: GPL-3.0-only
package com.josxtm.fm1screen.felucca;

import android.content.Context;
import android.graphics.Bitmap;
import android.os.Handler;
import android.os.Looper;
import android.webkit.RenderProcessGoneDetail;
import android.webkit.WebResourceRequest;
import android.webkit.WebResourceResponse;
import android.webkit.WebView;
import android.webkit.WebViewClient;

import org.json.JSONObject;
import org.json.JSONTokener;

import java.io.ByteArrayInputStream;
import java.io.ByteArrayOutputStream;
import java.io.IOException;
import java.io.InputStream;
import java.nio.charset.StandardCharsets;
import java.security.MessageDigest;
import java.util.Base64;
import java.util.concurrent.ExecutorService;
import java.util.concurrent.Executors;

/** Opt-in, one virtual frame per session. No SCREEN UI, USB, MIDI, audio or network binding. */
public final class FeluccaOfflinePreview implements AutoCloseable {
    private static final String DIR = "felucca-lab/";
    private static final int CHUNK = 32768;
    private static final String RECIPE_HASH =
            "1336175f6d5fe97d0984d80f5c7c3f8ab02f9723c5ae53f540e46c152bfa04b8";
    private static final String KERNEL_HASH =
            "732a235f196c95c5b3db31ec59865572f53520b29db326fdb33fa14757c577b0";
    private static final String REPLAY_HASH =
            "bd2cca52f1af8b7e2c890dabb3d901ea00ef04a032726061b23d5788e7403b67";
    private static final String POLICY = "default-src 'none'; script-src 'unsafe-inline' 'wasm-unsafe-eval'; "
            + "connect-src 'none'; base-uri 'none'; form-action 'none'";

    public enum Route {
        ORIGINAL("original", "felucca.wasm", 806310,
                "d4a73d499656b319d1cd88fd9b0fe2f5adc719cce3da59a6ad22e26f5d8b4f3b",
                "be958ccdd96fa929898101e6677192c0f6732683456668be04d62c7009378642"),
        BRIDGE_REPLAY("bridge", "felucca-bridge.wasm", 801521,
                "3a84a55ddde663ef56f1c26567a166d55a891a70f9eab6a0461941788ad3ff26",
                "05c817275cb37744f9e5b03bbb9ed0a98d2c61f7d249b3a8a1141ddfeee5a7b0");

        final String id, file, wasmHash, frameHash;
        final int length;
        Route(String id, String file, int length, String wasmHash, String frameHash) {
            this.id = id;
            this.file = file;
            this.length = length;
            this.wasmHash = wasmHash;
            this.frameHash = frameHash;
        }
    }

    public interface Callback {
        void onFrame(Frame frame);
        void onUnavailable(String reason);
    }

    public static final class Frame {
        public final Route route;
        public final String sha256;
        public final int draws;
        public final String provenance = "virtual-offline";
        public final boolean liveSynchronized = false;
        private final int[] argb;

        private Frame(Route route, String sha256, int draws, int[] argb) {
            this.route = route;
            this.sha256 = sha256;
            this.draws = draws;
            this.argb = argb;
        }

        public Bitmap toBitmap() {
            return Bitmap.createBitmap(argb, Rgb565.SIZE, Rgb565.SIZE, Bitmap.Config.ARGB_8888);
        }
    }

    @FunctionalInterface
    interface AssetSource { InputStream open(String path) throws IOException; }
    private final Context app;
    private final AssetSource assets;
    private final Handler main = new Handler(Looper.getMainLooper());
    private final ExecutorService io = Executors.newSingleThreadExecutor();
    private WebView view;
    private Callback callback;
    private boolean started, closed;
    private final Runnable timeout = () -> fail("Tiempo agotado en el motor virtual");

    public FeluccaOfflinePreview(Context context) {
        this(context, context.getApplicationContext().getAssets()::open);
    }

    // Package-private seam for deterministic offline negative tests.
    FeluccaOfflinePreview(Context context, AssetSource assets) {
        requireMain();
        app = context.getApplicationContext();
        this.assets = java.util.Objects.requireNonNull(assets);
    }

    /** Main thread. One call total; close() cancels pending delivery. */
    public void start(Route route, Callback listener) {
        requireMain();
        if (route == null || listener == null) throw new IllegalArgumentException("Datos incompletos");
        if (started || closed) throw new IllegalStateException("Sesión ya usada");
        started = true;
        callback = listener;
        main.postDelayed(timeout, 15000);
        io.execute(() -> {
            try {
                String payload = Base64.getEncoder().encodeToString(
                        checked(read(route.file, route.length), route.length, route.wasmHash));
                String recipe = route == Route.ORIGINAL ? "null" :
                        new String(checked(read("recipe.json", 590), 590, RECIPE_HASH), StandardCharsets.UTF_8);
                String scripts = new String(checked(read("kernel.js", 3629), 3629, KERNEL_HASH), StandardCharsets.UTF_8)
                        + "\n" + new String(checked(read("replay.js", 1179), 1179, REPLAY_HASH), StandardCharsets.UTF_8);
                String html = "<!doctype html><meta charset=utf-8>"
                        + "<meta http-equiv=\"Content-Security-Policy\" content=\"" + POLICY + "\">"
                        + "<script>" + scripts + "</script>";
                main.post(() -> open(route, payload, recipe, html));
            } catch (Exception e) {
                main.post(() -> fail("Assets Felucca ausentes o no coinciden con la revisión"));
            }
        });
    }

    private void open(Route route, String payload, String recipe, String html) {
        if (closed) return;
        try {
            view = new WebView(app);
            view.getSettings().setJavaScriptEnabled(true);
            view.getSettings().setAllowFileAccess(false);
            view.getSettings().setAllowContentAccess(false);
            view.getSettings().setBlockNetworkLoads(true);
            view.getSettings().setDomStorageEnabled(false);
            view.getSettings().setMediaPlaybackRequiresUserGesture(true);
            view.setWebViewClient(new WebViewClient() {
                private boolean sent;
                @Override public boolean shouldOverrideUrlLoading(WebView w, WebResourceRequest request) {
                    return true;
                }
                @Override public WebResourceResponse shouldInterceptRequest(WebView w, WebResourceRequest request) {
                    return new WebResourceResponse("text/plain", "UTF-8", new ByteArrayInputStream(new byte[0]));
                }
                @Override public void onPageFinished(WebView w, String url) {
                    if (closed || sent || w != view) return;
                    sent = true;
                    append(route, payload, recipe, 0);
                }
                @Override public boolean onRenderProcessGone(WebView w, RenderProcessGoneDetail detail) {
                    if (w == view) fail("Proceso WebView no disponible");
                    return true;
                }
            });
            view.loadDataWithBaseURL(null, html, "text/html", "UTF-8", null);
        } catch (RuntimeException e) {
            fail("WebView offline no disponible");
        }
    }

    private void append(Route route, String payload, String recipe, int offset) {
        if (closed) return;
        if (offset >= payload.length()) {
            evaluate("(function(){try{return JSON.stringify(FeluccaReplay.render("
                            + JSONObject.quote(route.id) + "," + recipe + "));}"
                            + "catch(e){return JSON.stringify({wasmError:e&&e.name||'Error'});}})()",
                    value -> {
                        if (closed) return;
                        io.execute(() -> decode(route, value));
                    });
            return;
        }
        int end = Math.min(payload.length(), offset + CHUNK);
        evaluate("FeluccaReplay.append(" + JSONObject.quote(payload.substring(offset, end)) + ")",
                ok -> {
                    if (closed) return;
                    if ("true".equals(ok)) append(route, payload, recipe, end);
                    else fail("No se pudo cargar el WASM virtual");
                });
    }

    private void evaluate(String script, android.webkit.ValueCallback<String> result) {
        try {
            view.evaluateJavascript(script, result);
        } catch (RuntimeException e) {
            fail("Error de ejecución WebView");
        }
    }

    private void decode(Route route, String value) {
        try {
            if (value == null || value.length() > 320000) throw new IOException("Tamaño");
            Object wrapped = new JSONTokener(value).nextValue();
            if (!(wrapped instanceof String) || ((String) wrapped).length() > 154500)
                throw new IOException("Respuesta WebView inválida");
            JSONObject obj = new JSONObject((String) wrapped);
            if (obj.has("wasmError")) {
                String engineError = obj.optString("wasmError");
                String category = switch (engineError) {
                    case "CompileError", "LinkError", "RuntimeError", "EvalError",
                            "ReferenceError", "TypeError", "RangeError" -> engineError;
                    default -> "Error";
                };
                main.post(() -> fail("Motor virtual WebView: " + category));
                return;
            }
            if (!"virtual-offline".equals(obj.getString("source")) || obj.getBoolean("live"))
                throw new IOException("Procedencia");
            int draws = obj.getInt("draws");
            if (draws <= 0) throw new IOException("Sin dibujo");
            byte[] binary = checked(Base64.getDecoder().decode(obj.getString("frame")),
                    Rgb565.BYTE_COUNT, route.frameHash);
            Frame frame = new Frame(route, route.frameHash, draws, Rgb565.decode(binary));
            main.post(() -> success(frame));
        } catch (Exception e) {
            main.post(() -> fail("WebAssembly no admitido o imagen virtual no verificada"));
        }
    }

    private byte[] read(String name, int maximum) throws IOException {
        try (InputStream input = assets.open(DIR + name)) {
            ByteArrayOutputStream out = new ByteArrayOutputStream();
            byte[] buf = new byte[8192];
            int n;
            while ((n = input.read(buf)) != -1) {
                if (out.size() + n > maximum) throw new IOException("Asset demasiado grande");
                out.write(buf, 0, n);
            }
            return out.toByteArray();
        }
    }

    private static byte[] checked(byte[] value, int expected, String sha) throws Exception {
        if (value.length != expected) throw new IOException("Tamaño inesperado");
        byte[] digest = MessageDigest.getInstance("SHA-256").digest(value);
        StringBuilder hex = new StringBuilder(64);
        for (byte b : digest) hex.append(Character.forDigit((b & 255) >>> 4, 16))
                .append(Character.forDigit(b & 15, 16));
        if (!sha.contentEquals(hex)) throw new IOException("SHA-256 inesperado");
        return value;
    }

    private void success(Frame frame) {
        if (closed) return;
        Callback listener = callback;
        close();
        listener.onFrame(frame);
    }

    private void fail(String reason) {
        if (closed) return;
        Callback listener = callback;
        close();
        listener.onUnavailable(reason);
    }

    @Override public void close() {
        requireMain();
        if (closed) return;
        closed = true;
        callback = null;
        main.removeCallbacksAndMessages(null);
        io.shutdownNow();
        WebView w = view;
        view = null;
        if (w != null) w.destroy(); // detached container; no navigate/reload on close
    }

    private static void requireMain() {
        if (Looper.myLooper() != Looper.getMainLooper())
            throw new IllegalStateException("Main thread required");
    }
}

