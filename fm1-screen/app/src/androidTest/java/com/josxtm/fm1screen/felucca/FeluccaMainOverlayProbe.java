// SPDX-License-Identifier: GPL-3.0-only
package com.josxtm.fm1screen.felucca;

import android.app.Activity;
import com.josxtm.fm1screen.MainActivity;
import android.app.Instrumentation;
import android.app.Application;
import android.app.UiAutomation;
import android.content.res.Configuration;
import android.os.Bundle;
import android.os.ParcelFileDescriptor;
import java.io.InputStream;
import java.util.concurrent.atomic.AtomicInteger;
import java.util.function.BooleanSupplier;
import android.content.Intent;
import android.os.SystemClock;
import android.graphics.Rect;
import android.graphics.Bitmap;
import android.graphics.BitmapFactory;
import android.graphics.Color;
import android.view.MotionEvent;
import java.io.File;
import java.io.FileOutputStream;
import android.util.Log;
import android.view.accessibility.AccessibilityNodeInfo;
import java.util.ArrayDeque;

/** Full SCREEN debug APK only; no physical device or live transport is required. */
public final class FeluccaMainOverlayProbe {
    private static final String TAG = "FeluccaProbe";
    private static final String ENTRY = "FELUCCA";
    private static final String CLOSE = "Cerrar visor virtual";
    private static final String EMPTY = "Sin imagen · LCD físico no sincronizado";

    public static void verify(Instrumentation host) throws Exception {
        Intent intent = new Intent().setClassName(host.getTargetContext(),
                "com.josxtm.fm1screen.MainActivity").addFlags(Intent.FLAG_ACTIVITY_NEW_TASK);
        if (!"com.josxtm.fm1screen.felucca".equals(host.getTargetContext().getPackageName()))
            throw new AssertionError("Acceptance APK must coexist with SCREEN 032");
        Activity activity = host.startActivitySync(intent);
        Lifecycle lifecycle = new Lifecycle(activity);
        host.runOnMainSync(() -> activity.getApplication().registerActivityLifecycleCallbacks(lifecycle));
        try {
            touchEntry(host);
            await(host, EMPTY);
            Log.i(TAG, "MAIN_ENTRY_TOUCH_PASS");
            click(host, "Inicio virtual");
            await(host, "Inicio virtual · NO LIVE");
            click(host, CLOSE);
            await(host, ENTRY);
            click(host, ENTRY);
            await(host, EMPTY);
            click(host, "Estado sintético");
            click(host, CLOSE);
            await(host, ENTRY);
            click(host, ENTRY);
            await(host, EMPTY);
            SystemClock.sleep(1200);
            await(host, EMPTY);
            click(host, CLOSE);
            await(host, ENTRY);
            if (lifecycle.pauses.get() != 0)
                throw new AssertionError("Opening the overlay paused MainActivity");
            Log.i(TAG, "MAIN_OVERLAY_PASS");

            verifyRotation(host, activity, lifecycle);
            verifyBackground(host, activity, lifecycle);
            verifyLanguages(host, activity, lifecycle);
            verifyDemoSwitch(host, (MainActivity) activity);
        } finally {
            try { host.getUiAutomation().setRotation(UiAutomation.ROTATION_UNFREEZE); }
            finally {
                host.runOnMainSync(() -> {
                    activity.getApplication().unregisterActivityLifecycleCallbacks(lifecycle);
                    activity.finish();
                });
            }
        }
    }

    private static void verifyDemoSwitch(Instrumentation host, MainActivity activity) {
        for (int cycle = 0; cycle < 3; cycle++) {
            click(host, "Abrir configuración");
            click(host, "Conexión");
            click(host, "DEMO");
            until(() -> !activity.getDemo(), "DEMO disabled");
            await(host, "RX ONLY · NO LIVE");
            host.runOnMainSync(() -> {
                activity.setWatching(true);
                activity.changeViewOnly(false);
                activity.refreshPicture();
                if (activity.getStreaming() || !activity.getViewOnly() ||
                        activity.getRequestBlocked() == null || activity.getCanAuthorizeControl())
                    throw new AssertionError("LAB allowed LCD request or remote control");
            });
            click(host, "Cerrar configuración");
            if (find(host, ENTRY) != null)
                throw new AssertionError("Virtual entry visible in physical mode");
            click(host, "Abrir configuración");
            click(host, "Conexión");
            click(host, "DEMO");
            until(activity::getDemo, "DEMO restored");
            click(host, "Cerrar configuración");
            await(host, ENTRY);
        }
        touchEntry(host);
        await(host, EMPTY);
        click(host, "Inicio virtual");
        await(host, "Inicio virtual · NO LIVE");
        click(host, CLOSE);
        Log.i(TAG, "MAIN_DEMO_RX_ONLY_PASS");
    }

    // Real coordinate injection, not accessibility ACTION_CLICK, to exercise hit testing.
    private static void touchEntry(Instrumentation host) {
        AccessibilityNodeInfo node = await(host, ENTRY);
        // A text descendant is not the touch target. Measure the tagged clickable
        // ancestor, not a larger unrelated container or the glyph bounds.
        AccessibilityNodeInfo button = null;
        for (int depth = 0; node != null && depth < 8; depth++, node = node.getParent()) {
            if (node.isClickable() && node.isEnabled() && node.isVisibleToUser()
                    && "felucca-entry".equals(node.getViewIdResourceName())) {
                button = node;
                break;
            }
        }
        if (button == null) {
            logVisibleNodes(host);
            throw new AssertionError("Tagged clickable entry missing");
        }
        Rect bounds = new Rect();
        button.getBoundsInScreen(bounds);
        float density = host.getTargetContext().getResources().getDisplayMetrics().density;
        if (bounds.width() < Math.round(48 * density) || bounds.height() < Math.round(48 * density)) {
            logVisibleNodes(host);
            throw new AssertionError("Entry touch target too small: " + bounds);
        }
        Log.i(TAG, "MAIN_ENTRY_TOUCH_BOUNDS " + bounds + " density=" + density);
        long now = SystemClock.uptimeMillis();
        for (int action : new int[]{MotionEvent.ACTION_DOWN, MotionEvent.ACTION_UP}) {
            MotionEvent event = MotionEvent.obtain(now, SystemClock.uptimeMillis(), action,
                    bounds.exactCenterX(), bounds.exactCenterY(), 0);
            try { host.sendPointerSync(event); } finally { event.recycle(); }
        }
    }

    // Exercise actual emulator rotation; MainActivity declares configuration changes.
    private static void verifyRotation(Instrumentation host, Activity activity, Lifecycle lifecycle) throws Exception {
        int initial = activity.getResources().getConfiguration().orientation;
        if (initial != Configuration.ORIENTATION_PORTRAIT && initial != Configuration.ORIENTATION_LANDSCAPE)
            throw new AssertionError("Unknown starting orientation");
        int target = initial == Configuration.ORIENTATION_PORTRAIT
                ? Configuration.ORIENTATION_LANDSCAPE : Configuration.ORIENTATION_PORTRAIT;
        int targetRotation = target == Configuration.ORIENTATION_LANDSCAPE
                ? UiAutomation.ROTATION_FREEZE_90 : UiAutomation.ROTATION_FREEZE_0;
        int initialRotation = initial == Configuration.ORIENTATION_LANDSCAPE
                ? UiAutomation.ROTATION_FREEZE_90 : UiAutomation.ROTATION_FREEZE_0;
        int pauses = lifecycle.pauses.get();
        click(host, ENTRY);
        await(host, EMPTY);
        click(host, "Inicio virtual");
        await(host, "Inicio virtual · NO LIVE");
        saveOverlayScreenshot(host, activity, initial);
        if (!host.getUiAutomation().setRotation(targetRotation))
            throw new AssertionError("Rotation command rejected");
        until(() -> activity.getResources().getConfiguration().orientation == target, "rotation");
        await(host, "Inicio virtual · NO LIVE");
        await(host, "Inicio virtual");
        await(host, "Estado sintético");
        await(host, "Cancelar");
        await(host, CLOSE);
        saveOverlayScreenshot(host, activity, target);
        click(host, "Estado sintético");
        await(host, "Estado sintético · NO LIVE");
        if (!host.getUiAutomation().setRotation(initialRotation))
            throw new AssertionError("Restore rotation rejected");
        until(() -> activity.getResources().getConfiguration().orientation == initial, "rotation restore");
        await(host, "Estado sintético · NO LIVE");
        click(host, CLOSE);
        await(host, ENTRY);
        if (lifecycle.pauses.get() != pauses || activity.isDestroyed())
            throw new AssertionError("Rotation unexpectedly paused or destroyed MainActivity");
        Log.i(TAG, "MAIN_OVERLAY_ROTATION_PASS");
    }

    private static void saveOverlayScreenshot(Instrumentation host, Activity activity, int orientation) throws Exception {
        boolean portrait = orientation == Configuration.ORIENTATION_PORTRAIT;
        Bitmap reference = BitmapFactory.decodeFile(new File(activity.getFilesDir(), "virtual-original.png").getAbsolutePath());
        if (reference == null || reference.getWidth() != 240 || reference.getHeight() != 240)
            throw new AssertionError("Missing original reference bitmap");
        try {
            long deadline = SystemClock.elapsedRealtime() + 10000;
            while (SystemClock.elapsedRealtime() < deadline) {
                host.waitForIdleSync();
                AccessibilityNodeInfo node = find(host, "Imagen virtual offline; no es el LCD físico");
                if (node == null) { SystemClock.sleep(120); continue; }
                Rect bounds = new Rect();
                node.getBoundsInScreen(bounds);
                node.recycle();
                Bitmap screenshot = host.getUiAutomation().takeScreenshot();
                if (screenshot == null) { SystemClock.sleep(120); continue; }
                try {
                    int pad = Math.round(4 * activity.getResources().getDisplayMetrics().density);
                    bounds.inset(pad, pad);
                    int side = Math.min(bounds.width(), bounds.height());
                    int available = Math.min(screenshot.getWidth(), screenshot.getHeight());
                    if (side >= available * 0.55f &&
                            (portrait ? screenshot.getHeight() > screenshot.getWidth() : screenshot.getWidth() > screenshot.getHeight()) &&
                            matchesVisibleFrame(screenshot, bounds, side, reference)) {
                        File output = new File(activity.getFilesDir(), portrait ? "overlay-portrait.png" : "overlay-landscape.png");
                        try (FileOutputStream stream = new FileOutputStream(output)) {
                            if (!screenshot.compress(Bitmap.CompressFormat.PNG, 100, stream))
                                throw new AssertionError("Could not save overlay screenshot");
                        }
                        Log.i(TAG, "OVERLAY_VISIBLE_FRAME " + (portrait ? "portrait" : "landscape") + " sidePx=" + side);
                        return;
                    }
                } finally { screenshot.recycle(); }
                SystemClock.sleep(120);
            }
            throw new AssertionError("Composited LCD not visible or too small");
        } finally { reference.recycle(); }
    }

    private static boolean matchesVisibleFrame(Bitmap shot, Rect bounds, int side, Bitmap reference) {
        // Compare bright, locally uniform reference samples rather than dark background pixels.
        int left = bounds.centerX() - side / 2, top = bounds.centerY() - side / 2;
        if (left < 0 || top < 0 || left + side > shot.getWidth() || top + side > shot.getHeight()) return false;
        int checked = 0, matched = 0;
        for (int y = 3; y < 237; y += 2) for (int x = 3; x < 237; x += 2) {
            int color = reference.getPixel(x, y);
            if (Math.max(Color.red(color), Math.max(Color.green(color), Color.blue(color))) < 100) continue;
            if (distance(color, reference.getPixel(x - 1, y)) > 20 ||
                    distance(color, reference.getPixel(x + 1, y)) > 20 ||
                    distance(color, reference.getPixel(x, y - 1)) > 20 ||
                    distance(color, reference.getPixel(x, y + 1)) > 20) continue;
            checked++;
            int sx = left + Math.min(side - 1, (int) ((x + 0.5f) * side / 240));
            int sy = top + Math.min(side - 1, (int) ((y + 0.5f) * side / 240));
            if (distance(color, shot.getPixel(sx, sy)) <= 55) matched++;
        }
        return checked >= 20 && matched * 100 >= checked * 75;
    }

    private static int distance(int a, int b) {
        return Math.abs(Color.red(a) - Color.red(b)) + Math.abs(Color.green(a) - Color.green(b)) +
                Math.abs(Color.blue(a) - Color.blue(b));
    }

    private static void verifyBackground(Instrumentation host, Activity activity, Lifecycle lifecycle) throws Exception {
        click(host, ENTRY);
        await(host, EMPTY);
        click(host, "Inicio virtual");
        await(host, "Inicio virtual · NO LIVE");
        int pauses = lifecycle.pauses.get(), resumes = lifecycle.resumes.get();
        shell(host, "input keyevent KEYCODE_HOME");
        until(() -> lifecycle.pauses.get() > pauses, "background pause");
        shell(host, "am start -W -n " + activity.getPackageName() + "/com.josxtm.fm1screen.MainActivity -f 0x20000000");
        until(() -> lifecycle.resumes.get() > resumes, "foreground resume");
        if (activity.isDestroyed()) throw new AssertionError("MainActivity recreated during background test");
        await(host, ENTRY);
        if (find(host, CLOSE) != null) throw new AssertionError("Overlay restored unexpectedly");
        click(host, ENTRY);
        await(host, EMPTY);
        SystemClock.sleep(1200);
        await(host, EMPTY);
        click(host, "Estado sintético");
        await(host, "Estado sintético · NO LIVE");
        click(host, CLOSE);
        await(host, ENTRY);
        Log.i(TAG, "MAIN_OVERLAY_BACKGROUND_PASS");
    }

    private static void verifyLanguages(Instrumentation host, Activity activity, Lifecycle lifecycle) {
        int pauses = lifecycle.pauses.get();
        click(host, ENTRY);
        await(host, EMPTY);
        click(host, "Inicio virtual");
        await(host, "Inicio virtual · NO LIVE");
        String[][] languages = {
                {"UK/USA", "Virtual startup", "Synthetic state", "Cancel", "Close virtual viewer"},
                {"DE", "Virtueller Start", "Synthetischer Zustand", "Abbrechen", "Virtuelle Ansicht schließen"},
                {"FR", "Démarrage virtuel", "État synthétique", "Annuler", "Fermer la vue virtuelle"},
                {"中文", "虚拟启动", "合成状态", "取消", "关闭虚拟查看器"},
                {"日本語", "仮想起動", "合成状態", "キャンセル", "仮想ビューアを閉じる"},
                {"РУС", "Виртуальный запуск", "Синтетическое состояние", "Отмена", "Закрыть виртуальный экран"},
                {"ES", "Inicio virtual", "Estado sintético", "Cancelar", CLOSE}
        };
        for (String[] row : languages) {
            click(host, row[0]);
            await(host, row[1] + " · NO LIVE");
            await(host, row[1]);
            await(host, row[2]);
            await(host, row[3]);
            await(host, row[4]);
        }
        click(host, "Estado sintético");
        await(host, "Estado sintético · NO LIVE");
        click(host, CLOSE);
        await(host, ENTRY);
        if (lifecycle.pauses.get() != pauses || activity.isDestroyed())
            throw new AssertionError("Language switch paused or destroyed MainActivity");
        Log.i(TAG, "MAIN_OVERLAY_LANGUAGES_PASS");
    }

    private static void shell(Instrumentation host, String command) throws Exception {
        try (InputStream input = new ParcelFileDescriptor.AutoCloseInputStream(
                host.getUiAutomation().executeShellCommand(command))) {
            byte[] buffer = new byte[1024];
            int total = 0, count;
            while ((count = input.read(buffer)) != -1) {
                total += count;
                if (total > 16384) throw new AssertionError("Unexpected shell output");
            }
        }
    }

    private static void until(BooleanSupplier condition, String reason) {
        long deadline = SystemClock.elapsedRealtime() + 20000;
        while (SystemClock.elapsedRealtime() < deadline) {
            if (condition.getAsBoolean()) return;
            SystemClock.sleep(100);
        }
        throw new AssertionError("Timeout: " + reason);
    }

    private static final class Lifecycle implements Application.ActivityLifecycleCallbacks {
        private final Activity target;
        final AtomicInteger pauses = new AtomicInteger(), resumes = new AtomicInteger();
        Lifecycle(Activity target) { this.target = target; }
        @Override public void onActivityCreated(Activity a, Bundle b) {}
        @Override public void onActivityStarted(Activity a) {}
        @Override public void onActivityResumed(Activity a) { if (a == target) resumes.incrementAndGet(); }
        @Override public void onActivityPaused(Activity a) { if (a == target) pauses.incrementAndGet(); }
        @Override public void onActivityStopped(Activity a) {}
        @Override public void onActivitySaveInstanceState(Activity a, Bundle b) {}
        @Override public void onActivityDestroyed(Activity a) {}
    }

    private static AccessibilityNodeInfo find(Instrumentation host, String label) {
        AccessibilityNodeInfo root = host.getUiAutomation().getRootInActiveWindow();
        if (root == null) return null;
        ArrayDeque<AccessibilityNodeInfo> queue = new ArrayDeque<>();
        queue.add(root);
        for (int count = 0; !queue.isEmpty() && count < 2000; count++) {
            AccessibilityNodeInfo node = queue.removeFirst();
            if (matches(node, label) && node.isVisibleToUser()) {
                Rect bounds = new Rect();
                node.getBoundsInScreen(bounds);
                if (!bounds.isEmpty()) return node;
            }
            for (int i = 0; i < node.getChildCount(); i++) {
                AccessibilityNodeInfo child = node.getChild(i);
                if (child != null) queue.addLast(child);
            }
        }
        return null;
    }

    private static boolean matches(AccessibilityNodeInfo node, String label) {
        return (node.getText() != null && label.contentEquals(node.getText())) ||
                (node.getContentDescription() != null && label.contentEquals(node.getContentDescription()));
    }

    private static void logVisibleNodes(Instrumentation host) {
        AccessibilityNodeInfo root = host.getUiAutomation().getRootInActiveWindow();
        if (root == null) { Log.e(TAG, "OVERLAY_TREE empty"); return; }
        ArrayDeque<AccessibilityNodeInfo> queue = new ArrayDeque<>();
        queue.add(root);
        for (int count = 0; !queue.isEmpty() && count < 120; count++) {
            AccessibilityNodeInfo node = queue.removeFirst();
            Rect bounds = new Rect();
            node.getBoundsInScreen(bounds);
            Log.e(TAG, "OVERLAY_TREE class=" + node.getClassName() + " text=" + node.getText()
                    + " desc=" + node.getContentDescription() + " visible=" + node.isVisibleToUser()
                    + " clickable=" + node.isClickable() + " bounds=" + bounds);
            for (int i = 0; i < node.getChildCount(); i++) {
                AccessibilityNodeInfo child = node.getChild(i);
                if (child != null) queue.addLast(child);
            }
        }
    }

    private static AccessibilityNodeInfo await(Instrumentation host, String label) {
        long deadline = SystemClock.elapsedRealtime() + 20000;
        while (SystemClock.elapsedRealtime() < deadline) {
            AccessibilityNodeInfo node = find(host, label);
            if (node != null) return node;
            SystemClock.sleep(100);
        }
        logVisibleNodes(host);
        throw new AssertionError("Missing visible label: " + label);
    }

    private static void click(Instrumentation host, String label) {
        AccessibilityNodeInfo node = await(host, label);
        for (int depth = 0; node != null && depth < 8; depth++, node = node.getParent()) {
            if (node.isClickable() && node.performAction(AccessibilityNodeInfo.ACTION_CLICK)) return;
        }
        logVisibleNodes(host);
        throw new AssertionError("Cannot click: " + label);
    }
}
