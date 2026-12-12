// SPDX-License-Identifier: GPL-3.0-only
package com.josxtm.fm1screen.felucca;

import android.app.Activity;
import android.app.Instrumentation;
import android.content.Intent;
import android.os.SystemClock;
import android.graphics.Rect;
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
                "com.josxtm.fm1screen.MainActivity").addFlags(Intent.FLAG_ACTIVITY_NEW_TASK)
                .putExtra("fm1.demo", true);
        Activity activity = host.startActivitySync(intent);
        try {
            click(host, ENTRY);
            await(host, EMPTY);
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
            Log.i(TAG, "MAIN_OVERLAY_PASS");
        } finally {
            host.runOnMainSync(activity::finish);
        }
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
