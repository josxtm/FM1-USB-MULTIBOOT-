package com.josxtm.fm1screen.felucca;

import org.junit.Test;
import static org.junit.Assert.*;

public class Rgb565Test {
    @Test public void decodesHighByteFirstIncludingFinalPixel() {
        byte[] source = new byte[Rgb565.BYTE_COUNT];
        source[0] = (byte) 0xf8;
        source[3] = (byte) 0x1f;
        source[source.length - 2] = 7;
        source[source.length - 1] = (byte) 0xe0;
        int[] pixels = Rgb565.decode(source);
        assertEquals(57600, pixels.length);
        assertEquals(0xffff0000, pixels[0]);
        assertEquals(0xff0000ff, pixels[1]);
        assertEquals(0xff000000, pixels[2]);
        assertEquals(0xff00ff00, pixels[pixels.length - 1]);
    }

    @Test public void rejectsWrongGeometry() {
        assertThrows(IllegalArgumentException.class, () -> Rgb565.decode(new byte[115199]));
        assertThrows(IllegalArgumentException.class, () -> Rgb565.decode(new byte[115201]));
    }
}
