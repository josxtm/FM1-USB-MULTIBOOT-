#include <openssl/sha.h>

#include <chrono>
#include <cstdio>
#include <cstdlib>
#include <fstream>
#include <numeric>

#include "rack.hpp"
using namespace lab;
using Clock = std::chrono::steady_clock;
void check(bool ok, const char* s) {
  if (!ok) {
    fprintf(stderr, "FAIL %s\n", s);
    exit(1);
  }
}
Bytes readPinned(const char* path, const char* pin) {
  std::ifstream in(path, std::ios::binary);
  Bytes bytes((std::istreambuf_iterator<char>(in)), {});
  unsigned char digest[32];
  SHA256(bytes.data(), bytes.size(), digest);
  char hash[65];
  for (int i = 0; i < 32; i++) sprintf(hash + 2 * i, "%02x", digest[i]);
  check(!strcmp(hash, pin), "SHA256 mismatch");
  return bytes;
}
void activate(Rack& r) {
  for (int i = 0; i < r.count; i++)
    for (int k = 0; k < 16; k++)
      check(r.event({144, 60 + k - i, 94.f, i}), "note on");
}
void compare(const Bytes& raw, const Bytes& aot) {
  Rack w, a;
  check(w.open(raw, {}, 1), "wasmi");
  check(a.open(raw, aot, 1), a.error);
  Block x, y;
  double err = 0, max = 0, ref = 0;
  auto both = [&](Event e) { check(a.event(e) && w.event(e), "event"); };
  activate(a);
  activate(w);
  for (int b = 0; b < 512; b++) {
    if (b == 100) both({0, 10, 1100});
    if (b == 165) both({0, 27, 45});
    if (b == 202) both({0, 29, 60});
    if (b == 250)
      for (int k = 60; k < 76; k++) both({128, k, 0});
    check(w.mix(x) && a.mix(y), "render A/B");
    for (int j = 0; j < Samples; j++) {
      double d = double(x[j]) - y[j];
      err += d * d;
      ref += x[j] * x[j];
      max = std::max(max, std::abs(d));
    }
  }
  printf("A/B samples=%d max_abs=%.10g relative_rms=%.10g\n", 512 * Samples,
         max, sqrt(err / ref));
  check(ref > 0 && sqrt(err / ref) < 0.001, "A/B divergence");
}
void isolation(const Bytes& raw, const Bytes& aot) {
  Rack r;
  check(r.open(raw, aot, 8), r.error);
  Block x;
  for (int k = 0; k < 8; k++) {
    check(r.event({144, 60 + k, 94, k}), "independent note");
    for (int j = k; j < 8; j++) {
      check(r.tracks[j].render(x), "solo");
      float peak = 0;
      for (float v : x) peak = std::max(peak, std::abs(v));
      check(j == k ? peak > 1e-5f : peak == 0, "cross-talk");
    }
  }
  printf("isolated=8 engine=%s\n", aot.empty() ? "Wasmi" : "WAMR");
}
void bench(const Bytes& raw, const Bytes& aot, int n, int blocks) {
  Rack r;
  check(r.open(raw, aot, n), r.error);
  activate(r);
  Block out;
  for (int i = 0; i < 32; i++) check(r.mix(out), "warmup");
  std::vector<long long> ns(blocks);
  float peak = 0;
  int late = 0;
  for (auto& d : ns) {
    auto start = Clock::now();
    check(r.mix(out), "mix");
    d = std::chrono::duration_cast<std::chrono::nanoseconds>(Clock::now() -
                                                             start)
            .count();
    late += d > 5333333;
    for (float v : out) peak = std::max(peak, std::abs(v));
  }
  check(peak > 0, "silent");
  std::sort(ns.begin(), ns.end());
  auto pct = [&](int p) { return ns[(blocks * p + 99) / 100 - 1] / 1000.; };
  printf(
      "%s tracks=%d voices=%d frames=256 blocks=%d mean_us=%.2f p50_us=%.2f "
      "p95_us=%.2f p99_us=%.2f max_us=%.2f late=%d peak=%.8f\n",
      aot.empty() ? "Wasmi" : "WAMR", n, n * 16, blocks,
      std::accumulate(ns.begin(), ns.end(), 0.) / blocks / 1000, pct(50),
      pct(95), pct(99), pct(100), late, peak);
}
int main(int argc, char** argv) {
  setbuf(stdout, nullptr);
  check(argc == 4, "bench ORIGINAL x86_64.aot blocks");
  auto raw = readPinned(
      argv[1],
      "b3be5876d7417a52ddba7a2691b94f1a7a0922fde2f205e704c1c975433671bb");
  auto aot = readPinned(
      argv[2],
      "089f58a57273812df1bbe3b63eb47d62394e96004a3d397712ecb8118d25bfaf");
  int b = atoi(argv[3]);
  check(b >= 1 && b <= 100000, "blocks");
  if (b == 46060) {
    bench(raw, aot, 1, b);
    return 0;
  }
  compare(raw, aot);
  isolation(raw, aot);
  isolation(raw, {});
  for (int n : {1, 2, 4, 8}) {
    bench(raw, aot, n, b);
    bench(raw, {}, n, b);
  }
}
