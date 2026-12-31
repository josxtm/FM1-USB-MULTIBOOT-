#include <cassert>
#include <cstdio>
#include <fstream>

#include "../engine/rack.hpp"
using namespace lab;
Bytes load(const char* path) {
  std::ifstream in(path, std::ios::binary);
  return Bytes((std::istreambuf_iterator<char>(in)), {});
}
int main(int argc, char** argv) {
  assert(argc == 3);
  Bytes raw = load(argv[1]), aot = load(argv[2]);
  Rack a, w;
  if (!a.open(raw, aot, 8)) {
    fprintf(stderr, "%s\n", a.error);
    return 1;
  }
  assert(w.open(raw, {}, 1));
  for (int i = 0; i < 16; i++) {
    assert(a.event({144, 60 + i, 94}));
    assert(w.event({144, 60 + i, 94}));
  }
  Block x, y;
  double err = 0, ref = 0;
  for (int b = 0; b < 64; b++) {
    if (b == 20) {
      assert(a.event({0, 10, 1100}));
      assert(w.event({0, 10, 1100}));
    }
    if (b == 40) {
      for (int i = 0; i < 16; i++) {
        assert(a.event({128, 60 + i, 0}));
        assert(w.event({128, 60 + i, 0}));
      }
    }
    assert(a.mix(x) && w.mix(y));
    for (int i = 0; i < Samples; i++) {
      ref += y[i] * y[i];
      err += (x[i] - y[i]) * (x[i] - y[i]);
    }
  }
  printf(
      "AArch64 Linux QEMU | WAMR 8x16 vs Wasmi 1x16 identical events, averaged "
      "| 32768 samples | ref energy %.9g | relative RMS %.9g\n",
      ref, sqrt(err / ref));
  return !(ref > 0 && sqrt(err / ref) < .001);
}
