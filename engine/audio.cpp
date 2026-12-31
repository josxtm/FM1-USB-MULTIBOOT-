#include <jni.h>
#include <oboe/Oboe.h>

#include <chrono>
#include <thread>

#include "fifo.hpp"

namespace lab {
using Clock = std::chrono::steady_clock;
struct Sink final : oboe::AudioStreamDataCallback {
  AudioFifo pcm;
  oboe::DataCallbackResult onAudioReady(oboe::AudioStream*, void* data,
                                        int32_t frames) override {
    pcm.consume(static_cast<float*>(data), frames);
    return oboe::DataCallbackResult::Continue;
  }
};
struct Session {
  std::shared_ptr<Sink> sink = std::make_shared<Sink>();
  Ring<Event, 512> events;
  std::atomic<bool> stop{false};
  std::atomic<long long> blocks{0}, late{0}, worst{0}, total{0}, xruns{-1},
      buffer{0}, api{0};
  bool sweep = false;
  int run(const Bytes& raw, const Bytes& aot, int tracks, bool test) {
    Rack rack;
    if (!rack.open(raw, aot, tracks)) return 1;
    if (stop) return 0;
    if (test) {
      for (int i = 0; i < tracks; i++)
        for (int k = 0; k < 16; k++)
          if (!rack.event({144, 60 + k - i, 94.f, i})) return 3;
    }
    oboe::AudioStreamBuilder builder;
    builder.setDirection(oboe::Direction::Output)
        ->setPerformanceMode(oboe::PerformanceMode::LowLatency)
        ->setSharingMode(oboe::SharingMode::Shared)
        ->setFormat(oboe::AudioFormat::Float)
        ->setSampleRate(48000)
        ->setChannelCount(2)
        ->setDataCallback(sink);
    std::shared_ptr<oboe::AudioStream> stream;
    if (builder.openStream(stream) != oboe::Result::OK) return 2;
    if (stream->getSampleRate() != 48000 || stream->getChannelCount() != 2 ||
        stream->getFormat() != oboe::AudioFormat::Float) {
      stream->close();
      return 2;
    }
    stream->setBufferSizeInFrames(2 * stream->getFramesPerBurst());
    buffer = stream->getBufferSizeInFrames();
    api = stream->getAudioApi() == oboe::AudioApi::AAudio ? 1 : 2;
    int result = 0;
    auto last = Clock::now();
    while (!stop.load(std::memory_order_relaxed)) {
      Block* out = sink->pcm.reserve();
      if (!out) {
        if (Clock::now() - last > std::chrono::seconds(2)) {
          result = 5;
          break;
        }
        std::this_thread::sleep_for(std::chrono::microseconds(500));
        continue;
      }
      auto begin = Clock::now();
      for (int i = 0; i < 64; i++) {
        auto e = events.peek();
        if (!e) break;
        if (e->type == 1)
          sweep = e->value != 0;
        else if (!rack.event(*e))
          result = 3;
        events.pop();
      }
      auto b = blocks.load();
      if (sweep &&
          !rack.event({0, 10, 4200.f + 4000.f * std::sin(float(b) * .00838f)}))
        result = 3;
      if (result || !rack.mix(*out)) {
        result = 3;
        break;
      }
      sink->pcm.commit();
      last = Clock::now();
      long long ns =
          std::chrono::duration_cast<std::chrono::nanoseconds>(last - begin)
              .count();
      total += ns;
      if (ns > worst) worst = ns;
      if (ns > 5333333) late++;
      blocks = b + 1;
      if (b == 2 && stream->requestStart() != oboe::Result::OK) {
        result = 4;
        break;
      }
      if (test && b + 1 == 46060) break;
      if ((b & 63) == 63) {
        auto x = stream->getXRunCount();
        if (x) xruns = x.value();
      }
    }
    auto x = stream->getXRunCount();
    if (x) xruns = x.value();
    stream->requestStop();
    stream->close();
    return result;
  }
};
}  // namespace lab
using namespace lab;
#define FN(ret, name) \
  extern "C" JNIEXPORT ret JNICALL Java_org_fm1_flowlab_Lab_##name
static Session* session(jlong h) { return reinterpret_cast<Session*>(h); }
static Bytes copyBytes(JNIEnv* env, jbyteArray a) {
  if (!a) return {};
  auto n = env->GetArrayLength(a);
  Bytes b(n);
  env->GetByteArrayRegion(a, 0, n, reinterpret_cast<jbyte*>(b.data()));
  return b;
}
FN(jlong, createSession)(JNIEnv*, jclass) {
  return reinterpret_cast<jlong>(new Session);
}
FN(jint, playNative)
(JNIEnv* env, jclass, jlong h, jbyteArray data, jbyteArray aot, jint tracks,
 jboolean test) {
  auto raw = copyBytes(env, data);
  if (env->ExceptionCheck()) return 1;
  auto code = copyBytes(env, aot);
  if (env->ExceptionCheck()) return 1;
  return session(h)->run(raw, code, tracks, test);
}
FN(jboolean, enqueue)(JNIEnv*, jclass, jlong h, jint kind, jint id, jfloat v) {
  auto& q = session(h)->events;
  auto e = q.reserve();
  if (!e) return JNI_FALSE;
  *e = {kind, id, v};
  q.commit();
  return JNI_TRUE;
}
FN(void, requestStop)(JNIEnv*, jclass, jlong h) { session(h)->stop = true; }
FN(void, releaseSession)(JNIEnv*, jclass, jlong h) { delete session(h); }
FN(void, snapshot)(JNIEnv* env, jclass, jlong h, jlongArray a) {
  auto& s = *session(h);
  jlong data[] = {s.blocks.load(),
                  s.late.load(),
                  s.worst.load() / 1000,
                  s.total.load() / 1000,
                  s.xruns.load(),
                  s.sink->pcm.gaps.load(),
                  s.sink->pcm.missing.load(),
                  s.buffer.load(),
                  s.api.load()};
  env->SetLongArrayRegion(a, 0, 9, data);
}
