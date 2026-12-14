// SPDX-License-Identifier: GPL-3.0-only
package com.josxtm.fm1screen.felucca;

import android.app.Instrumentation;
import android.content.Context;
import android.graphics.Bitmap;
import android.os.Build;
import android.os.Debug;
import android.os.SystemClock;
import android.util.Log;
import android.webkit.WebView;

import org.json.JSONObject;

import java.io.File;
import java.io.FileOutputStream;
import java.io.ByteArrayInputStream;
import java.io.FileNotFoundException;
import java.io.InputStream;
import java.io.ByteArrayOutputStream;
import java.util.concurrent.atomic.AtomicInteger;
import java.security.MessageDigest;
import java.util.concurrent.CompletableFuture;
import java.util.concurrent.TimeUnit;
import java.util.concurrent.atomic.AtomicBoolean;

/** Dedicated offline laboratory probe. Never runs as part of the production UI. */
public final class FeluccaDeviceProbe {
    private static final String TAG = "FeluccaProbe";
    private static final int CYCLES = 50;
    private static final int CANCELLATIONS = 20;
    private FeluccaDeviceProbe() {}

    public static void verify(Instrumentation host) throws Exception {
        Context context = host.getTargetContext();
        Log.i(TAG, "BASE " + new JSONObject().put("api", Build.VERSION.SDK_INT)
                .put("abi", Build.SUPPORTED_ABIS[0]).put("appPssKiB", Debug.getPss())
                .put("cyclesPerRoute", CYCLES));
        for (int cycle = 0; cycle < CYCLES; cycle++) {
            for (FeluccaOfflinePreview.Route route : FeluccaOfflinePreview.Route.values()) {
                CompletableFuture<FeluccaOfflinePreview.Frame> done = new CompletableFuture<>();
                long start = SystemClock.elapsedRealtime();
                host.runOnMainSync(() -> {
                    FeluccaOfflinePreview test = new FeluccaOfflinePreview(context);
                    test.start(route, new FeluccaOfflinePreview.Callback() {
                        public void onFrame(FeluccaOfflinePreview.Frame f) { done.complete(f); }
                        public void onUnavailable(String e) {
                            done.completeExceptionally(new IllegalStateException(e));
                        }
                    });
                });
                FeluccaOfflinePreview.Frame frame = done.get(20, TimeUnit.SECONDS);
                long elapsed = SystemClock.elapsedRealtime() - start;
                if (frame.liveSynchronized || frame.route != route || !frame.sha256.equals(route.frameHash)
                        || !"virtual-offline".equals(frame.provenance) || frame.draws <= 0)
                    throw new AssertionError("Unexpected frame provenance or signature");
                Bitmap bitmap = frame.toBitmap();
                try {
                    if (bitmap.getWidth() != 240 || bitmap.getHeight() != 240)
                        throw new AssertionError("Unexpected dimensions");
                    // Round-trip each Android bitmap to independent R5G6B5 samples, including alpha.
                    int[] argb = new int[240 * 240];
                    bitmap.getPixels(argb, 0, 240, 0, 0, 240, 240);
                    MessageDigest hash = MessageDigest.getInstance("SHA-256");
                    for (int pixel : argb) {
                        if ((pixel >>> 24) != 255) throw new AssertionError("Nonopaque pixel");
                        int r = (pixel >>> 19) & 31;
                        int g = (pixel >>> 10) & 63;
                        int b = (pixel >>> 3) & 31;
                        hash.update((byte) ((r << 3) | (g >>> 3)));
                        hash.update((byte) ((g << 5) | b));
                    }
                    StringBuilder bmpHash = new StringBuilder(64);
                    for (byte b : hash.digest())
                        bmpHash.append(Character.forDigit((b & 255) >>> 4, 16))
                               .append(Character.forDigit(b & 15, 16));
                    if (!frame.sha256.contentEquals(bmpHash))
                        throw new AssertionError("Bitmap colors or byte order changed");
                    if (cycle == 0) {
                        File output = new File(context.getFilesDir(), "virtual-" + route.id + ".png");
                        try (FileOutputStream stream = new FileOutputStream(output)) {
                            if (!bitmap.compress(Bitmap.CompressFormat.PNG, 100, stream))
                                throw new AssertionError("Could not save framebuffer PNG");
                        }
                    }
                } finally {
                    bitmap.recycle();
                }
                Log.i(TAG, "FRAME " + new JSONObject().put("cycle", cycle).put("route", route.id)
                        .put("durationMs", elapsed).put("appPssKiB", Debug.getPss())
                        .put("width", 240).put("height", 240).put("draws", frame.draws)
                        .put("rgb565_sha256", frame.sha256).put("provenance", frame.provenance)
                        .put("liveSynchronized", frame.liveSynchronized));
            }
        }
        AtomicBoolean stale = new AtomicBoolean(false);
        for (int cycle = 0; cycle < CANCELLATIONS; cycle++) {
            FeluccaOfflinePreview.Route route = FeluccaOfflinePreview.Route.values()[cycle % 2];
            host.runOnMainSync(() -> {
                FeluccaOfflinePreview cancelled = new FeluccaOfflinePreview(context);
                cancelled.start(route, new FeluccaOfflinePreview.Callback() {
                    public void onFrame(FeluccaOfflinePreview.Frame f) { stale.set(true); }
                    public void onUnavailable(String e) { stale.set(true); }
                });
                cancelled.close();
                cancelled.close();
            });
        }
        host.waitForIdleSync();
        Thread.sleep(1000);
        host.waitForIdleSync();
        if (stale.get()) throw new AssertionError("Callback after close");
        verifyRejectedAssets(host, context);
        android.content.pm.PackageInfo provider = WebView.getCurrentWebViewPackage();
        if (provider == null) throw new AssertionError("WebView provider unavailable");
        Log.i(TAG, "AFTER " + new JSONObject().put("appPssKiB", Debug.getPss())
                .put("cancelSuppressedCallbacks", true).put("cancelledSessions", CANCELLATIONS)
                .put("webViewPackage", provider.packageName)
                .put("webViewVersion", provider.versionName));
    }

    private static void verifyRejectedAssets(Instrumentation host, Context context) throws Exception {
        reject(host, context, FeluccaOfflinePreview.Route.ORIGINAL, "felucca.wasm", true);
        reject(host, context, FeluccaOfflinePreview.Route.ORIGINAL, "felucca.wasm", false);
        reject(host, context, FeluccaOfflinePreview.Route.BRIDGE_REPLAY, "felucca-bridge.wasm", false);
        reject(host, context, FeluccaOfflinePreview.Route.BRIDGE_REPLAY, "recipe.json", false);
        reject(host, context, FeluccaOfflinePreview.Route.ORIGINAL, "kernel.js", false);
        reject(host, context, FeluccaOfflinePreview.Route.ORIGINAL, "replay.js", false);
        Log.i(TAG, "ASSET_REJECTION_PASS 6/6");
    }

    private static void reject(Instrumentation host, Context context, FeluccaOfflinePreview.Route route,
                               String target, boolean missing) throws Exception {
        CompletableFuture<String> done = new CompletableFuture<>();
        AtomicInteger callbacks = new AtomicInteger();
        host.runOnMainSync(() -> {
            FeluccaOfflinePreview test = new FeluccaOfflinePreview(context, path -> {
                if (!path.equals("felucca-lab/" + target)) return context.getAssets().open(path);
                if (missing) throw new FileNotFoundException(target);
                try (InputStream input = context.getAssets().open(path)) {
                    ByteArrayOutputStream output = new ByteArrayOutputStream();
                    byte[] buffer = new byte[8192];
                    int n;
                    while ((n = input.read(buffer)) != -1) {
                        if (output.size() + n > 1024 * 1024) throw new AssertionError("Fixture size");
                        output.write(buffer, 0, n);
                    }
                    byte[] data = output.toByteArray();
                    if (data.length == 0) throw new AssertionError("Empty fixture");
                    data[0] ^= 1; // same length, changed digest
                    return new ByteArrayInputStream(data);
                }
            });
            test.start(route, new FeluccaOfflinePreview.Callback() {
                public void onFrame(FeluccaOfflinePreview.Frame frame) {
                    callbacks.incrementAndGet();
                    done.completeExceptionally(new AssertionError("Rejected asset produced a frame"));
                }
                public void onUnavailable(String reason) {
                    callbacks.incrementAndGet();
                    done.complete(reason);
                }
            });
        });
        String reason = done.get(20, TimeUnit.SECONDS);
        if (!"Assets Felucca ausentes o no coinciden con la revisión".equals(reason))
            throw new AssertionError("Incorrect rejection: " + target + ": " + reason);
        host.waitForIdleSync();
        if (callbacks.get() != 1) throw new AssertionError("Repeated terminal callback");
    }
}
