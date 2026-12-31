package org.fm1.flowlab;

// Channel voice byte stream. Dispatch notes and CC, ignore clock and SysEx.
final class StreamMidi {
  interface Sink {
    void send(int type, int key, int value);
  }
  private final Sink sink;
  private int status, first = -1;
  StreamMidi(Sink sink) {
    this.sink = sink;
  }
  synchronized void feed(byte[] bytes, int off, int len) {
    for (int i = off; i < off + len; i++) {
      int b = bytes[i] & 255;
      if (b >= 248)
        continue;
      if (b >= 128) {
        status = b < 240 ? b & 240 : 0;
        first = -1;
      } else if (status == 0 || status == 192 || status == 208) {
        continue;
      } else if (first < 0)
        first = b;
      else {
        if (status == 128 || status == 144 || status == 176)
          sink.send(status == 144 && b == 0 ? 128 : status, first, b);
        first = -1;
      }
    }
  }
}
