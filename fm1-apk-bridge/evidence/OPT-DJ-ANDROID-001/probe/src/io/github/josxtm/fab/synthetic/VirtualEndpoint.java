package io.github.josxtm.fab.synthetic;

import android.media.midi.MidiDeviceService;
import android.media.midi.MidiReceiver;
import java.io.IOException;
import java.util.Arrays;

public final class VirtualEndpoint extends MidiDeviceService {
    static final String NAME = "FM1-FAB-SYNTHETIC";
    static final byte[][] INPUT = {
        {(byte)0x90, 0x3c, 0x40}, {(byte)0xb0, 0x01, 0x20}, {(byte)0x80, 0x3c, 0x00}
    };
    static final byte[][] OUTPUT = {
        {(byte)0x91, 0x3d, 0x41}, {(byte)0xb1, 0x01, 0x21}, {(byte)0x81, 0x3d, 0x01}
    };

    @Override public MidiReceiver[] onGetInputPortReceivers() {
        return new MidiReceiver[] { new MidiReceiver() {
            @Override public void onSend(byte[] bytes, int offset, int count, long timestamp) throws IOException {
                byte[] input = Arrays.copyOfRange(bytes, offset, offset + count);
                for (int i = 0; i < INPUT.length; i++) {
                    if (Arrays.equals(input, INPUT[i])) {
                        getOutputPortReceivers()[0].send(OUTPUT[i], 0, OUTPUT[i].length, timestamp);
                        return;
                    }
                }
            }
        }};
    }
}
