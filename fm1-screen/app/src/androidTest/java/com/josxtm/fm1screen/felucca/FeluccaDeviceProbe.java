// SPDX-License-Identifier: GPL-3.0-only
package com.josxtm.fm1screen.felucca;

import android.app.Instrumentation;
import android.graphics.Bitmap;
import java.util.concurrent.CompletableFuture;
import java.util.concurrent.TimeUnit;
import java.util.concurrent.atomic.AtomicBoolean;

/** Opt-in test, requires the pinned debug assets staged before building. */
public final class FeluccaDeviceProbe {
    private FeluccaDeviceProbe() {}

    public static void verify(Instrumentation host) throws Exception {
        for (FeluccaOfflinePreview.Route route : FeluccaOfflinePreview.Route.values()) {
            CompletableFuture<FeluccaOfflinePreview.Frame> done = new CompletableFuture<>();
            host.runOnMainSync(() -> {
                FeluccaOfflinePreview test = new FeluccaOfflinePreview(host.getTargetContext());
                test.start(route, new FeluccaOfflinePreview.Callback() {
                    public void onFrame(FeluccaOfflinePreview.Frame f) { done.complete(f); }
                    public void onUnavailable(String e) {
                        done.completeExceptionally(new IllegalStateException(e));
                    }
                });
            });
            FeluccaOfflinePreview.Frame frame = done.get(20, TimeUnit.SECONDS);
            if (frame.liveSynchronized || frame.route != route || !frame.sha256.equals(route.frameHash)
                    || !"virtual-offline".equals(frame.provenance) || frame.draws <= 0)
                throw new AssertionError("Unexpected frame provenance or signature");
            Bitmap bitmap = frame.toBitmap();
            if (bitmap.getWidth() != 240 || bitmap.getHeight() != 240)
                throw new AssertionError("Unexpected dimensions");
            bitmap.recycle();
        }
        AtomicBoolean stale = new AtomicBoolean(false);
        host.runOnMainSync(() -> {
            FeluccaOfflinePreview cancelled = new FeluccaOfflinePreview(host.getTargetContext());
            cancelled.start(FeluccaOfflinePreview.Route.ORIGINAL, new FeluccaOfflinePreview.Callback() {
                public void onFrame(FeluccaOfflinePreview.Frame f) { stale.set(true); }
                public void onUnavailable(String e) { stale.set(true); }
            });
            cancelled.close();
            cancelled.close();
        });
        host.waitForIdleSync();
        Thread.sleep(500);
        host.waitForIdleSync();
        if (stale.get()) throw new AssertionError("Callback after close");
    }
}
