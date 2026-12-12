// SPDX-License-Identifier: GPL-3.0-only
package com.josxtm.fm1screen.felucca;

import android.content.Context;
import android.graphics.Color;
import android.graphics.Bitmap;
import android.view.Gravity;
import android.widget.Button;
import android.widget.ImageView;
import android.widget.LinearLayout;
import android.widget.TextView;

/** Independent opt-in consumer. Never writes to SCREEN's physical framebuffer. */
public final class FeluccaVirtualPanel extends LinearLayout {
    private final ImageView image;
    private final TextView status;
    private FeluccaOfflinePreview session;
    private long generation;

    public FeluccaVirtualPanel(Context context) {
        super(context);
        setOrientation(VERTICAL);
        setGravity(Gravity.CENTER_HORIZONTAL);
        setBackgroundColor(Color.rgb(20, 27, 30));
        int pad = dp(12);
        setPadding(pad, pad, pad, pad);

        TextView title = new TextView(context);
        title.setText("FELUCCA 1.8.4 · VIRTUAL OFFLINE");
        title.setTextColor(Color.WHITE);
        title.setTextSize(18);
        title.setGravity(Gravity.CENTER);
        addView(title, new LayoutParams(-1, -2));

        status = new TextView(context);
        status.setTag("felucca-status");
        status.setTextColor(Color.WHITE);
        status.setGravity(Gravity.CENTER);
        addView(status, new LayoutParams(-1, -2));
        image = new ImageView(context);
        image.setTag("felucca-image");
        image.setContentDescription("Imagen virtual offline; no es el LCD físico");
        image.setScaleType(ImageView.ScaleType.FIT_CENTER);
        // Keep the action strip above the weighted image, inside the visible area.
        LinearLayout actions = new LinearLayout(context);
        actions.setOrientation(HORIZONTAL);
        addView(actions, new LayoutParams(-1, -2));
        addButton(actions, "Inicio virtual", "felucca-original", () ->
                render(FeluccaOfflinePreview.Route.ORIGINAL));
        addButton(actions, "Estado sintético", "felucca-bridge", () ->
                render(FeluccaOfflinePreview.Route.BRIDGE_REPLAY));
        addButton(actions, "Cancelar", "felucca-cancel", this::clear);
        addView(image, new LayoutParams(-1, 0, 1f));
        clear();
    }

    private int dp(int value) {
        return Math.round(value * getResources().getDisplayMetrics().density);
    }

    private void addButton(LinearLayout row, String label, String tag, Runnable run) {
        Button button = new Button(getContext());
        button.setText(label);
        button.setAllCaps(false);
        button.setContentDescription(label);
        button.setTag(tag);
        button.setOnClickListener(v -> run.run());
        row.addView(button, new LayoutParams(0, -2, 1f));
    }

    /** Must be called on UI thread. A replacement invalidates the previous session. */
    private void render(FeluccaOfflinePreview.Route route) {
        clear();
        final long ticket = generation;
        status.setText("Generando imagen virtual…");
        session = new FeluccaOfflinePreview(getContext());
        session.start(route, new FeluccaOfflinePreview.Callback() {
            @Override public void onFrame(FeluccaOfflinePreview.Frame frame) {
                if (ticket != generation) return;
                session = null;
                if (frame.route != route || frame.liveSynchronized ||
                        !"virtual-offline".equals(frame.provenance)) {
                    status.setText("Imagen virtual no verificada");
                    return;
                }
                Bitmap bitmap = frame.toBitmap();
                image.setImageBitmap(bitmap);
                status.setText(route == FeluccaOfflinePreview.Route.ORIGINAL
                        ? "Inicio virtual · NO LIVE"
                        : "Estado sintético · NO LIVE");
            }
            @Override public void onUnavailable(String reason) {
                if (ticket != generation) return;
                session = null;
                image.setImageDrawable(null);
                status.setText("No disponible · " + reason);
            }
        });
    }

    /** Drop the displayed bitmap and suppress pending callbacks. Safe to repeat. */
    public void clear() {
        generation++;
        if (session != null) {
            session.close();
            session = null;
        }
        image.setImageDrawable(null);
        status.setText("Sin imagen · LCD físico no sincronizado");
    }

    @Override protected void onDetachedFromWindow() {
        clear();
        super.onDetachedFromWindow();
    }
}
