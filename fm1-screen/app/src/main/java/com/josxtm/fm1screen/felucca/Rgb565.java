// SPDX-License-Identifier: GPL-3.0-only
package com.josxtm.fm1screen.felucca;

final class Rgb565 {
    static final int SIZE = 240;
    static final int BYTE_COUNT = SIZE * SIZE * 2;

    private Rgb565() {}

    static int[] decode(byte[] bytes) {
        if (bytes.length != BYTE_COUNT) throw new IllegalArgumentException("Expected 240x240 RGB565");
        int[] pixels = new int[SIZE * SIZE];
        for (int i = 0; i < pixels.length; i++) {
            int word = ((bytes[2 * i] & 255) << 8) | (bytes[2 * i + 1] & 255);
            int r = (word >>> 11) & 31, g = (word >>> 5) & 63, b = word & 31;
            pixels[i] = 0xff000000 | ((r << 3 | r >>> 2) << 16)
                    | ((g << 2 | g >>> 4) << 8) | (b << 3 | b >>> 2);
        }
        return pixels;
    }
}
