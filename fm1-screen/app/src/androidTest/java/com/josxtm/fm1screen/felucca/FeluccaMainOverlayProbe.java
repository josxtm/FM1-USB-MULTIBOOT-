// SPDX-License-Identifier: GPL-3.0-only
package com.josxtm.fm1screen.felucca;

import android.app.Activity;
import android.app.Instrumentation;
import android.content.Intent;
import android.os.SystemClock;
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
            if (node.getText() != null && label.contentEquals(node.getText()) && node.isVisibleToUser())
                return node;
            for (int i = 0; i < node.getChildCount(); i++) {
                AccessibilityNodeInfo child = node.getChild(i);
                if (child != null) queue.addLast(child);
            }
        }
        return null;
    }

    private static AccessibilityNodeInfo await(Instrumentation host, String label) {
        long deadline = SystemClock.elapsedRealtime() + 20000;
        while (SystemClock.elapsedRealtime() < deadline) {
            AccessibilityNodeInfo node = find(host, label);
            if (node != null) return node;
            SystemClock.sleep(100);
        }
        throw new AssertionError("Missing visible label: " + label);
    }

    private static void click(Instrumentation host, String label) {
        AccessibilityNodeInfo node = await(host, label);
        for (int depth = 0; node != null && depth < 8; depth++, node = node.getParent()) {
            if (node.isClickable() && node.performAction(AccessibilityNodeInfo.ACTION_CLICK)) return;
        }
        throw new AssertionError("Cannot click: " + label);
    }
}
