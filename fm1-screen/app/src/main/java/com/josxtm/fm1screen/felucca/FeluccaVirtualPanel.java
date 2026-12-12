// SPDX-License-Identifier: GPL-3.0-only
package com.josxtm.fm1screen.felucca;

import android.content.Context;
import android.graphics.Color;
import android.graphics.Bitmap;
import android.graphics.drawable.BitmapDrawable;
import android.content.res.ColorStateList;
import android.util.TypedValue;
import android.view.Gravity;
import android.widget.Button;
import android.widget.ImageView;
import android.widget.LinearLayout;
import android.widget.TextView;

/** Independent opt-in consumer. Never writes to SCREEN's physical framebuffer. */
public final class FeluccaVirtualPanel extends LinearLayout {
    private final ImageView image;
    private final TextView status, title;
    private final LinearLayout controls, actions;
    private boolean stacked;
    private boolean wide;
    private final Button original, synthetic, cancel;
    private Labels labels;
    private enum State { EMPTY, BUSY, ORIGINAL, SYNTHETIC, INVALID, UNAVAILABLE }
    private State state = State.EMPTY;

    /** Localized labels supplied by SCREEN; standalone lab uses Spanish defaults. */
    public static final class Labels {
        private final String title, description, original, synthetic, cancel, busy, invalid, unavailable, empty;
        public Labels(String title, String description, String original, String synthetic, String cancel, String busy, String invalid, String unavailable, String empty) {
            this.title = title;
            this.description = description;
            this.original = original;
            this.synthetic = synthetic;
            this.cancel = cancel;
            this.busy = busy;
            this.invalid = invalid;
            this.unavailable = unavailable;
            this.empty = empty;
        }
        private boolean sameAs(Labels other) {
            return other != null && title.equals(other.title) &&
                    description.equals(other.description) &&
                    original.equals(other.original) &&
                    synthetic.equals(other.synthetic) &&
                    cancel.equals(other.cancel) &&
                    busy.equals(other.busy) &&
                    invalid.equals(other.invalid) &&
                    unavailable.equals(other.unavailable) &&
                    empty.equals(other.empty);
        }
    }
    private static final Labels SPANISH = new Labels("FELUCCA 1.8.4 · VIRTUAL OFFLINE",
            "Imagen virtual offline; no es el LCD físico", "Inicio virtual", "Estado sintético",
            "Cancelar", "Generando imagen virtual…", "Imagen virtual no verificada",
            "No disponible", "Sin imagen · LCD físico no sincronizado");
    private FeluccaOfflinePreview session;
    private long generation;

    public FeluccaVirtualPanel(Context context) {
        super(context);
        setOrientation(VERTICAL);
        setGravity(Gravity.CENTER_HORIZONTAL);
        setBackgroundColor(Color.rgb(20, 27, 30));
        int pad = dp(8);
        setPadding(pad, pad, pad, pad);

        controls = new LinearLayout(context);
        controls.setOrientation(VERTICAL);
        controls.setGravity(Gravity.CENTER_VERTICAL);
        addView(controls, new LayoutParams(-1, -2));

        title = new TextView(context);
        title.setTextColor(Color.rgb(141, 229, 201));
        title.setTextSize(16);
        title.setGravity(Gravity.CENTER);
        controls.addView(title, new LayoutParams(-1, -2));

        status = new TextView(context);
        status.setTag("felucca-status");
        status.setTextColor(Color.WHITE);
        status.setTextSize(13);
        status.setGravity(Gravity.CENTER);
        controls.addView(status, new LayoutParams(-1, -2));
        image = new ImageView(context);
        image.setTag("felucca-image");
        image.setScaleType(ImageView.ScaleType.FIT_CENTER);
        image.setBackgroundColor(Color.rgb(8, 13, 16));
        image.setPadding(dp(4), dp(4), dp(4), dp(4));
        // Keep the action strip above the weighted image, inside the visible area.
        actions = new LinearLayout(context);
        actions.setOrientation(HORIZONTAL);
        controls.addView(actions, new LayoutParams(-1, -2));
        original = addButton(actions, "felucca-original", () ->
                render(FeluccaOfflinePreview.Route.ORIGINAL));
        synthetic = addButton(actions, "felucca-bridge", () ->
                render(FeluccaOfflinePreview.Route.BRIDGE_REPLAY));
        cancel = addButton(actions, "felucca-cancel", this::clear);
        addView(image, new LayoutParams(-1, 0, 1f));
        setLabels(SPANISH);
        clear();
    }

    @Override protected void onMeasure(int widthSpec, int heightSpec) {
        int width = MeasureSpec.getSize(widthSpec), height = MeasureSpec.getSize(heightSpec);
        boolean next = width >= dp(440) && width > height * 1.25f;
        if (next != wide) {
            wide = next;
            setOrientation(wide ? HORIZONTAL : VERTICAL);
            setGravity(Gravity.CENTER);
        }
        // Large landscape tablets have room for independent, legible actions.
        boolean stack = wide && height >= dp(280);
        if (stack != stacked) {
            stacked = stack;
            actions.setOrientation(stack ? VERTICAL : HORIZONTAL);
            for (Button button : new Button[]{original, synthetic, cancel}) {
                LayoutParams bp = new LayoutParams(stack ? -1 : 0, -2, stack ? 0f : 1f);
                if (stack) bp.topMargin = dp(4);
                button.setLayoutParams(bp);
                button.setMinHeight(dp(stack ? 56 : 48));
                button.setAutoSizeTextTypeUniformWithConfiguration(stack ? 14 : 11,
                        stack ? 18 : 14, 1, TypedValue.COMPLEX_UNIT_SP);
            }
        }
        LayoutParams cp = (LayoutParams) controls.getLayoutParams();
        LayoutParams ip = (LayoutParams) image.getLayoutParams();
        int cw = wide ? Math.min(dp(300), width * 45 / 100) : -1;
        int ch = wide ? -1 : -2;
        int iw = wide ? 0 : -1, ih = wide ? -1 : 0;
        if (cp.width != cw || cp.height != ch) {
            cp.width = cw; cp.height = ch;
            cp.rightMargin = wide ? dp(8) : 0;
            controls.setLayoutParams(cp);
        }
        if (ip.width != iw || ip.height != ih) {
            ip.width = iw; ip.height = ih; ip.weight = 1f;
            image.setLayoutParams(ip);
        }
        super.onMeasure(widthSpec, heightSpec);
    }

    private int dp(int value) {
        return Math.round(value * getResources().getDisplayMetrics().density);
    }

    private Button addButton(LinearLayout row, String tag, Runnable run) {
        Button button = new Button(getContext());
        button.setAllCaps(false);
        button.setMinWidth(0);
        button.setMinimumWidth(0);
        button.setMinHeight(dp(48));
        button.setPadding(dp(4), dp(4), dp(4), dp(4));
        button.setMaxLines(2);
        button.setAutoSizeTextTypeUniformWithConfiguration(11, 14, 1, TypedValue.COMPLEX_UNIT_SP);
        button.setTextColor(Color.WHITE);
        button.setBackgroundTintList(ColorStateList.valueOf(Color.rgb(49, 70, 76)));
        button.setTag(tag);
        button.setOnClickListener(v -> run.run());
        row.addView(button, new LayoutParams(0, -2, 1f));
        return button;
    }

    public void setLabels(Labels next) {
        if (next.sameAs(labels)) return;
        labels = next;
        title.setText(next.title);
        image.setContentDescription(next.description);
        label(original, next.original);
        label(synthetic, next.synthetic);
        label(cancel, next.cancel);
        showState(state);
    }

    private static void label(Button button, String text) {
        button.setText(text);
        button.setContentDescription(text);
    }

    private void showState(State next) {
        state = next;
        status.setText(switch (next) {
            case EMPTY -> labels.empty;
            case BUSY -> labels.busy;
            case ORIGINAL -> labels.original + " · NO LIVE";
            case SYNTHETIC -> labels.synthetic + " · NO LIVE";
            case INVALID -> labels.invalid;
            case UNAVAILABLE -> labels.unavailable;
        });
    }

    /** Must be called on UI thread. A replacement invalidates the previous session. */
    private void render(FeluccaOfflinePreview.Route route) {
        clear();
        final long ticket = generation;
        showState(State.BUSY);
        session = new FeluccaOfflinePreview(getContext());
        session.start(route, new FeluccaOfflinePreview.Callback() {
            @Override public void onFrame(FeluccaOfflinePreview.Frame frame) {
                if (ticket != generation) return;
                session = null;
                if (frame.route != route || frame.liveSynchronized ||
                        !"virtual-offline".equals(frame.provenance)) {
                    showState(State.INVALID);
                    return;
                }
                Bitmap bitmap = frame.toBitmap();
                // Preserve the actual 240x240 samples; no density rescaling or smoothing.
                bitmap.setDensity(Bitmap.DENSITY_NONE);
                BitmapDrawable drawable = new BitmapDrawable(getResources(), bitmap);
                drawable.setFilterBitmap(false);
                image.setImageDrawable(drawable);
                showState(route == FeluccaOfflinePreview.Route.ORIGINAL
                        ? State.ORIGINAL : State.SYNTHETIC);
            }
            @Override public void onUnavailable(String reason) {
                if (ticket != generation) return;
                session = null;
                image.setImageDrawable(null);
                android.util.Log.w("FeluccaPreview", reason);
                showState(State.UNAVAILABLE);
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
        showState(State.EMPTY);
    }

    @Override protected void onDetachedFromWindow() {
        clear();
        super.onDetachedFromWindow();
    }
}
