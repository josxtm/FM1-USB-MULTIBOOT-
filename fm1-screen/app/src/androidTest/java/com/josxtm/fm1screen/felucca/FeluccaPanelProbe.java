// SPDX-License-Identifier: GPL-3.0-only
package com.josxtm.fm1screen.felucca;

import android.app.Activity;
import android.app.Instrumentation;
import android.content.Intent;
import android.graphics.Bitmap;
import android.graphics.RectF;
import android.graphics.drawable.BitmapDrawable;
import android.os.SystemClock;
import android.widget.ImageView;
import android.widget.TextView;
import android.util.Log;
import java.security.MessageDigest;
import java.util.concurrent.atomic.AtomicReference;

/** End-to-end view consumer proof, distinct from the existing 20 adapter sessions. */
public final class FeluccaPanelProbe {
    private static final String TAG = "FeluccaProbe";
    public static void verify(Instrumentation host) throws Exception {
        Intent intent = new Intent().setClassName(host.getTargetContext(),
                "com.josxtm.fm1screen.lab.FeluccaLabActivity")
                .addFlags(Intent.FLAG_ACTIVITY_NEW_TASK);
        Activity activity = host.startActivitySync(intent);
        try {
            ImageView image = activity.getWindow().getDecorView().findViewWithTag("felucca-image");
            TextView status = activity.getWindow().getDecorView().findViewWithTag("felucca-status");
            if (image == null || status == null) throw new AssertionError("Panel missing");
            for (FeluccaOfflinePreview.Route route : FeluccaOfflinePreview.Route.values()) {
                String tag = route == FeluccaOfflinePreview.Route.ORIGINAL ? "felucca-original" : "felucca-bridge";
                host.runOnMainSync(() -> {
                    if (!activity.getWindow().getDecorView().findViewWithTag(tag).performClick())
                        throw new AssertionError("Missing action");
                });
                AtomicReference<String> digest = new AtomicReference<>();
                long deadline = SystemClock.elapsedRealtime() + 20000;
                while (SystemClock.elapsedRealtime() < deadline && digest.get() == null) {
                    host.runOnMainSync(() -> {
                        if (image.getDrawable() instanceof BitmapDrawable drawable) {
                            try { digest.set(hash(drawable.getBitmap())); }
                            catch (Exception e) { throw new AssertionError(e); }
                            if (!status.getText().toString().contains("NO LIVE"))
                                throw new AssertionError("Missing virtual label");
                        }
                    });
                    if (digest.get() == null) Thread.sleep(100);
                }
                if (!route.frameHash.equals(digest.get()))
                    throw new AssertionError("Incorrect displayed bitmap: " + route);
                host.waitForIdleSync();
                host.runOnMainSync(() -> verifyGeometry(image));
                Log.i(TAG, "PANEL_FRAME " + route.id + " " + digest.get());
            }
            host.runOnMainSync(() -> {
                activity.getWindow().getDecorView().findViewWithTag("felucca-original").performClick();
                activity.getWindow().getDecorView().findViewWithTag("felucca-cancel").performClick();
                if (image.getDrawable() != null) throw new AssertionError("Stale bitmap");
            });
            Thread.sleep(1000);
            host.runOnMainSync(() -> {
                if (image.getDrawable() != null || !status.getText().toString().startsWith("Sin imagen"))
                    throw new AssertionError("Callback after cancellation");
                activity.getWindow().getDecorView().findViewWithTag("felucca-original").performClick();
                activity.finish();
            });
            host.waitForIdleSync();
            Thread.sleep(1000);
            host.runOnMainSync(() -> {
                if (image.getDrawable() != null) throw new AssertionError("Bitmap after exit");
            });
            Log.i(TAG, "PANEL_LIFECYCLE_PASS");
            Log.i(TAG, "PANEL_GEOMETRY_PASS");
        } finally {
            host.runOnMainSync(activity::finish);
        }
    }

    private static void verifyGeometry(ImageView image) {
        if (!(image.getDrawable() instanceof BitmapDrawable drawable))
            throw new AssertionError("Missing displayed bitmap");
        if (drawable.isFilterBitmap() || drawable.getIntrinsicWidth() != 240 ||
                drawable.getIntrinsicHeight() != 240 || image.getScaleType() != ImageView.ScaleType.FIT_CENTER)
            throw new AssertionError("LCD samples or scaling policy changed");
        RectF frame = new RectF(0, 0, 240, 240);
        image.getImageMatrix().mapRect(frame);
        float w = image.getWidth() - image.getPaddingLeft() - image.getPaddingRight();
        float h = image.getHeight() - image.getPaddingTop() - image.getPaddingBottom();
        if (frame.width() <= 0 || Math.abs(frame.width() - frame.height()) > 1 ||
                frame.left < -1 || frame.top < -1 || frame.right > w + 1 || frame.bottom > h + 1 ||
                Math.abs(frame.centerX() - w / 2) > 2 || Math.abs(frame.centerY() - h / 2) > 2)
            throw new AssertionError("LCD not square, centered and fully visible: " + frame + " / " + w + "x" + h);
    }

    private static String hash(Bitmap bitmap) throws Exception {
        if (bitmap.getWidth() != 240 || bitmap.getHeight() != 240)
            throw new AssertionError("Incorrect bitmap size");
        int[] pixels = new int[240 * 240];
        bitmap.getPixels(pixels, 0, 240, 0, 0, 240, 240);
        MessageDigest sha = MessageDigest.getInstance("SHA-256");
        for (int p : pixels) {
            if ((p >>> 24) != 255) throw new AssertionError("Alpha");
            int r = (p >>> 19) & 31, g = (p >>> 10) & 63, b = (p >>> 3) & 31;
            sha.update((byte)((r << 3) | (g >>> 3)));
            sha.update((byte)((g << 5) | b));
        }
        StringBuilder out = new StringBuilder(64);
        for (byte b : sha.digest()) out.append(Character.forDigit((b & 255) >>> 4, 16))
                .append(Character.forDigit(b & 15, 16));
        return out.toString();
    }
}
