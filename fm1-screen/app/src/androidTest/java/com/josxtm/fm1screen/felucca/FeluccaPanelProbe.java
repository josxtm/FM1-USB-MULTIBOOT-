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
    // Public, event-free capture SCREEN-EMU-003 (run 49235893004, artifact 16727960237).
    // P6 source SHA-256 a870d5390fe74c3fdd9afe2fe83fd97bd6313bc9683093e3ef7f9031fbced5a4.
    // Derived RGB565 BE; lossless 27-color palette + zlib indices. Test-only, not raw native framebuffer.
    private static final String CENTRAL_RGB565_SHA = "ae70b3a63bda2a600e66a5d676d3acbc137070753da779a7d7aeaf4192126808";
    private static final String CENTRAL_ARGB_SHA = "81601facbe131abc46f17cd0d550f652954baefc7bd5782f28a55fb92fbe60f6";
    private static final String CENTRAL_PALETTE = "0841108218c321042945318639c742084a494c7f528a5acb630c6b4d738e7bcf84108c5194929cd3a514ad55b596c618d69adedbef5d";
    private static final String CENTRAL_CAPTURE =
            "eNrtnQtz8iwThlOQw4OcT22///9DPyBnjTa21Xese08nQpLNcsGyITYzdh0IBHpqvZF/k8jb38dl/xZi9wMmRXjzCBoLhwfwkn8r" +
            "kXv5OVqtdVjsEKGvqZSTWhXuqmFc0cj9O1eNaVAc9+jak2YaYORySm1/VlxnWXCzLoXfAUaHtU55D29vh1/lTZPGPbZGraRjlQdi" +
            "27Fky8aFDiVXCwn9Rsx6vZK1p7wM35vXtRg+YofGqdrzstr5NnQ889oNbftTCaFWvMSdxvO/e/Oi1sXEujlB2KkvDll3Mh9aSf4K" +
            "b8hLCccPD+Ylum3jIh9OvCgEdGdeJx7MK45lg90yQY+8yKeC+sd4a6bCjjh0xltwyTRzf2v+/ufxbIyUwcpwFs/INdwO5ZafM/ob" +
            "+crRJs1PeV22ogj95v33y/vRQndabww9zI8nvGgIucOvrq+urDces55Eoe9pczUdPWL9/KDnBUx6wfMgCAQCgUCgP683hG8XentK" +
            "02qNv6e3JzRtC/lvmqMnNG3r+O/qCU2B95V4iTZFrBaF84Zi7EgpM0NdE7/smVk2FMp5lrcP59p1xiNbpiSuD1qBR1+6eCOWXzY1" +
            "i51rr0Lu47V0LGkvmIoUp8rLPWFMW8bIZV47uueBUh44D6wIC8+IiORio0W0y90sejz6cqJ0t77cVcKoeefaq9a7eNXUmbQ1UdmR" +
            "t1bMtcjiEss+NNrJ0rQPjE3taUEvmjrDF63GRgU6+iq81lyJZ4N1jY3+2muvO3nnrp7g9vKaaQiHkwfPMvBrk5AkVs4tGqAjaU0d" +
            "eI29ZlpOrJbBnnvdxyvmpml1Gy/Vi8iSUkXGUwihmEgfDb3YaBnGDhZ90sAsTLw+iSu8ko2hKM+87uNd9OZksJNXz0g8ap14nfP1" +
            "n/m1QTUPXDD1UzC3TrFWyshH3sA3DCfTqbWipry11128bDn9W1xwjZvH0u3XeRfD20y1Ha6AW4oz8pJpmoCIrcm6fjFu5vkr/WXe" +
            "2aUJp1538DKz4vFlQrIgsLEE0zYKl3mLKVnzlrvM4Lm2noaLNxW3SM0lRO2QKkfezYQ1mM5DT/yp1535aiFiY6gTo302a2n23fn7" +
            "4Lc8xSJCXLFXOxcNTgxbOfKSIL7jVdetvm19Rej687srnW17WE8CL/AC7494Kfmx5yvZbVej6U2mq/aS23iJSTnXx79j++ezWxS+" +
            "8MyG/2sTTFzOSd3GK2Ocl3UpJ73XtDY4jXf+VWUXr8taqFwXN1kVHReFLzyTepqKmeCQlDBZ3cBLfE5pws3maLLeaVrOFDqbjcou" +
            "3nZ/dsW3Gf1PhbqEakMhLwclLc5Erif43kw7uV5obpoeI3OjG5J8Myf7eIezNyr781W1cBHTNo2mwriePl2mLU1dpljm+syi2pY5" +
            "HAh2/ItG076Pe/Z8nLY7eGNDjBuVnby0xGIZkxBjzp4sCjMvqS9giA3eOrylqbKRH9v3O9hTpXcknYlXZdquVOcDE9IIousXCNJo" +
            "uhkaLfqPZ5WrpkteXZITrYF4ZCr7RWHBK6UMarPRpC7Y05GVnNPceuuox9/lLV5EdEJFohxXfjM0fMmmnp5VrpoueQkRcZw8JtNl" +
            "gUdf1Ka4dBuNZn2WYSUggsxiCFXPvs/r6pc7pdeYVSe3mjFLxihKg+NZ5arpyfztI7IaZbYs9M/RpkCxQDYa7cZ+KhNejV2llXCW" +
            "7Oddzt/6hNQ3mnm/Gc99U2UfTMvKVdP5+bc9tcksSRtFk8lUWOYrsnyWnb8qGIe3eo1h/Iq0ZCyl9vOSNnd8czg3uvShXH3BuZ93" +
            "w3RxP8r6qOqiwWfV38qmwoLXqa1Gj8Nb7r9HP4QzKbMpYLmXN4TV/XdutGYlWslWPCfJZCqHiulc+cJ05qVumPFtkVQpp8LM256n" +
            "3Wmj2bhGqFkjDhmzfomjnac7edvcm9dXc6N58EFdzVfVdJmvrpmu8tW4fp4WwV+shr9ePxOy13Q4c8vhybL+rMG9Kdla/Z+ZwvMg" +
            "8AIv8D4dr88n8lff6Fl6PjM9l79o6m95j2jbq7/BdOI9b+P1d7cXnvMOXTa96Y3xba83mL7i+L7a+0iv9r7Zq71PCAKBXu4F6CfT" +
            "Il29AO3i9vvt29nT6e2lhvfn73s/nYAXeIEXeIEXeIEXeIEXeIEXeIEXeIEXeIEXeIEXeIEXeIEXeIEXeIEXeIEXeIEXeIEXeIEX" +
            "eIEXeIEXeIEXeIEXeIEXeIEXeIEXeIEXeHfx5j8s4IX5C7zAC7zAC7zAC7zAC7zAC7zAC7zAC7zAC7zAC7zAC7zAC7zAC7zAC7zA" +
            "C7zAC7zAC7zAC7zAC7zAC7zAC7zAC7zAC7zAC7zAC7zAu4v31X7P69V+r+3Vfo/v5X5vEQQCgUAgEAgEAoG+EqG9yA2VZ7I7FR11" +
            "Q+WZ7F59fEEgEAgEAoHuLN7+XkXIWGTWSy9b8ZVoxcNU7885aO/aEeG8PqwvFWXdsvgeyxlOsJxzkPd90tGtKcUdMc6UBbMw/RDa" +
            "jtiqcwuDrEHrXcmXrcsVMJCp3mLgkBRhvnhRnhOZVsDs871s5adi6kN2WYoPxuR7uCcvdXUrZcejICKITqY2LC51NJCi7WBGqyNa" +
            "hsLhrB94h3rjtXW8UCCHVPtIrfovmI9y9kcdffZReSs+/mCP4A31YYhEJEMdcRLScGhLx45rYecxTkipymdVzzvW+2N1q5TU59f5" +
            "xM517L2V8cjbOfcAXtI7sVQeY2mhPl7j1UjQTqARmLvSP5WvDGPlnep1ZFM7RWhVxvnA+XLsZK7DWra9Rl51z4Cm0RVFyftAM0IK" +
            "fexQLO2kKYSgt4yEPOKStsZZbK0QiVU+FiryXK8UPZquI86UXrLEqNSnEKe85r7ji4q0pAMvl6KMjdBdGg5dimhkMO5TKUpKKasb" +
            "n9aBLOtd59vWceZbKPj5Gviz9nTAn/XtEBwn3iwfEM+oRnEZVyxF56gj3bV4rmnd4Gm0bUvDqPKhkMmyXsa0TmhVML1G3SGI+Roq" +
            "1guVOVzyOs5h4MXu/SH5WdoSomVUCq8IZed13o5MuMM4Ot4+SSZTPRXxjoeUXEnXyKaQlkPXj2PZus+Pz9Di+X+fnx8BP4S3kzHE" +
            "MlsLL6p3/zp/YxH6uY/DcA10uNh7/8nCCXcgEAgEej79H5H4efU=";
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
            verifyCentralCapture(host, activity, image, status);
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


    /** Inject a pinned central-emulator capture only into the instrumentation view.
     * This tests the real decoder and Android display; it is NOT a live transport. */
    private static void verifyCentralCapture(Instrumentation host, Activity activity,
                                             ImageView image, TextView status) throws Exception {
        byte[] packed = java.util.Base64.getDecoder().decode(CENTRAL_CAPTURE);
        if (!"867f78d9d21addb390f8e0cff9a986624e519b732760901ab759a7f78ddf087a".equals(
                hex(MessageDigest.getInstance("SHA-256").digest(packed))))
            throw new AssertionError("Central fixture compressed digest");
        byte[] indices = new byte[240 * 240 + 1];
        java.util.zip.Inflater inflater = new java.util.zip.Inflater();
        int n = 0;
        try {
            inflater.setInput(packed);
            while (!inflater.finished() && n < indices.length) {
                int count = inflater.inflate(indices, n, indices.length - n);
                if (count == 0 && !inflater.finished()) throw new AssertionError("Central fixture stalled");
                n += count;
            }
            if (!inflater.finished() || inflater.getRemaining() != 0 || n != 240 * 240)
                throw new AssertionError("Central fixture size/trailing data");
        } finally { inflater.end(); }
        byte[] frame = new byte[Rgb565.BYTE_COUNT];
        for (int i = 0; i < n; i++) {
            int index = indices[i] & 255;
            if (index >= CENTRAL_PALETTE.length() / 4) throw new AssertionError("Central palette index");
            int word = Integer.parseInt(CENTRAL_PALETTE.substring(index * 4, index * 4 + 4), 16);
            frame[i * 2] = (byte)(word >>> 8);
            frame[i * 2 + 1] = (byte)word;
        }
        if (!CENTRAL_RGB565_SHA.equals(hex(MessageDigest.getInstance("SHA-256").digest(frame))))
            throw new AssertionError("Central fixture digest");
        int[] pixels = Rgb565.decode(frame);
        MessageDigest argb = MessageDigest.getInstance("SHA-256");
        for (int p : pixels) {
            argb.update((byte)(p >>> 24)); argb.update((byte)(p >>> 16));
            argb.update((byte)(p >>> 8)); argb.update((byte)p);
        }
        if (!CENTRAL_ARGB_SHA.equals(hex(argb.digest()))) throw new AssertionError("Central ARGB decode");
        host.runOnMainSync(() -> {
            activity.getWindow().getDecorView().findViewWithTag("felucca-cancel").performClick();
            Bitmap bitmap = Bitmap.createBitmap(pixels, 240, 240, Bitmap.Config.ARGB_8888);
            bitmap.setDensity(Bitmap.DENSITY_NONE);
            BitmapDrawable drawable = new BitmapDrawable(activity.getResources(), bitmap);
            drawable.setFilterBitmap(false);
            image.setImageDrawable(drawable);
            status.setText("CENTRAL LAB · NO LIVE"); // test-only injection
        });
        host.waitForIdleSync();
        host.runOnMainSync(() -> {
            verifyGeometry(image);
            try {
                Bitmap bitmap = ((BitmapDrawable) image.getDrawable()).getBitmap();
                if (!CENTRAL_RGB565_SHA.equals(hash(bitmap))) throw new AssertionError("Central LCD round trip");
                int[] actual = new int[240 * 240];
                bitmap.getPixels(actual, 0, 240, 0, 0, 240, 240);
                if (!java.util.Arrays.equals(pixels, actual)) throw new AssertionError("Central displayed pixels");
            } catch (Exception e) { throw new AssertionError(e); }
            if (!status.getText().toString().contains("NO LIVE")) throw new AssertionError("Central provenance");
            activity.getWindow().getDecorView().findViewWithTag("felucca-cancel").performClick();
            if (image.getDrawable() != null || !status.getText().toString().startsWith("Sin imagen"))
                throw new AssertionError("Central frame not cleared");
        });
        Log.i(TAG, "CENTRAL_LCD_REPLAY_PASS 57600 " + CENTRAL_RGB565_SHA);
    }

    private static String hex(byte[] bytes) {
        StringBuilder out = new StringBuilder(bytes.length * 2);
        for (byte b : bytes) out.append(Character.forDigit((b & 255) >>> 4, 16))
                .append(Character.forDigit(b & 15, 16));
        return out.toString();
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
