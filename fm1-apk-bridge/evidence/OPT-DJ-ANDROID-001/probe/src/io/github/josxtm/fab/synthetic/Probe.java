package io.github.josxtm.fab.synthetic;

import android.app.Activity;
import android.app.Instrumentation;
import android.media.midi.*;
import android.os.Bundle;
import android.os.Handler;
import android.os.HandlerThread;
import java.util.Arrays;
import java.util.Locale;
import java.util.concurrent.CountDownLatch;
import java.util.concurrent.LinkedBlockingQueue;
import java.util.concurrent.TimeUnit;
import java.util.concurrent.atomic.AtomicReference;

public final class Probe extends Instrumentation {
    private static void require(boolean valid, String reason) {
        if (!valid) throw new IllegalStateException(reason);
    }
    private static String hex(byte[] bytes) {
        StringBuilder s = new StringBuilder();
        for (byte b : bytes) s.append(String.format(Locale.ROOT, "%02x", b & 0xff));
        return s.toString();
    }
    @Override public void onCreate(Bundle args) { super.onCreate(args); start(); }
    @SuppressWarnings("deprecation") // This probe tests MIDI 1.0, including API 31.
    @Override public void onStart() {
        Bundle result = new Bundle();
        HandlerThread callbacks = new HandlerThread("fab-midi-open");
        callbacks.start();
        try {
            MidiManager manager = getTargetContext().getSystemService(MidiManager.class);
            require(manager != null, "NO_MIDI_MANAGER");
            MidiDeviceInfo target = null;
            for (MidiDeviceInfo candidate : manager.getDevices()) {
                if (candidate.getType() != MidiDeviceInfo.TYPE_VIRTUAL) continue;
                if (!VirtualEndpoint.NAME.equals(candidate.getProperties().getString(MidiDeviceInfo.PROPERTY_NAME))) continue;
                require(target == null, "AMBIGUOUS_SYNTHETIC_ENDPOINT");
                target = candidate;
            }
            require(target != null, "NO_TYPE_VIRTUAL_ENDPOINT");
            require(target.isPrivate(), "ENDPOINT_NOT_PRIVATE");
            require(target.getInputPortCount() == 1 && target.getOutputPortCount() == 1, "UNEXPECTED_PORT_COUNT");
            result.putString("enumeration", "TYPE_VIRTUAL private 1 input / 1 output");
            CountDownLatch ready = new CountDownLatch(1);
            AtomicReference<MidiDevice> opened = new AtomicReference<>();
            manager.openDevice(target, new MidiManager.OnDeviceOpenedListener() {
                @Override public void onDeviceOpened(MidiDevice device) {
                    opened.set(device);
                    ready.countDown();
                }
            }, new Handler(callbacks.getLooper()));
            require(ready.await(5, TimeUnit.SECONDS) && opened.get() != null, "OPEN_TIMEOUT_OR_REJECTED");
            try (MidiDevice device = opened.get(); MidiInputPort send = device.openInputPort(0);
                 MidiOutputPort receive = device.openOutputPort(0)) {
                require(send != null && receive != null, "PORT_OPEN_FAILED");
                LinkedBlockingQueue<byte[]> queue = new LinkedBlockingQueue<>();
                receive.connect(new MidiReceiver() {
                    @Override public void onSend(byte[] b, int o, int n, long t) {
                        queue.add(Arrays.copyOfRange(b, o, o + n));
                    }
                });
                byte[] negative = { (byte)0x90, 0x3e, 0x40 };
                send.send(negative, 0, negative.length, 0);
                require(queue.poll(300, TimeUnit.MILLISECONDS) == null, "UNEXPECTED_NEGATIVE_REPLY");
                result.putString("negative", hex(negative) + " -> no reply (300 ms)");
                for (int i = 0; i < VirtualEndpoint.INPUT.length; i++) {
                    byte[] input = VirtualEndpoint.INPUT[i];
                    send.send(input, 0, input.length, 0);
                    byte[] reply = queue.poll(4, TimeUnit.SECONDS);
                    require(Arrays.equals(VirtualEndpoint.OUTPUT[i], reply), "TX_RX_MISMATCH_" + i);
                    result.putString("vector_" + (i + 1), hex(input) + " -> " + hex(reply));
                }
                require(queue.poll(300, TimeUnit.MILLISECONDS) == null, "UNEXPECTED_EXTRA_REPLY");
            }
            result.putString("verdict", "PASS_TYPE_VIRTUAL_SYNTHETIC_3_OF_3");
            finish(Activity.RESULT_OK, result);
        } catch (Exception failure) {
            result.putString("verdict", "FAIL_TYPE_VIRTUAL_SYNTHETIC");
            result.putString("reason", failure.toString());
            finish(Activity.RESULT_CANCELED, result);
        } finally { callbacks.quitSafely(); }
    }
}
