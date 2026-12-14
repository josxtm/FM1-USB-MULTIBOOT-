// SPDX-License-Identifier: GPL-3.0-only
package com.josxtm.fm1screen.lab;

import android.app.Activity;
import android.os.Bundle;
import com.josxtm.fm1screen.felucca.FeluccaVirtualPanel;

/** Laboratory-only host; not declared in SCREEN's production manifest. */
public final class FeluccaLabActivity extends Activity {
    private FeluccaVirtualPanel panel;
    @Override public void onCreate(Bundle state) {
        super.onCreate(state);
        panel = new FeluccaVirtualPanel(this);
        setContentView(panel);
    }
    @Override protected void onStop() {
        if (panel != null) panel.clear();
        super.onStop();
    }
}
