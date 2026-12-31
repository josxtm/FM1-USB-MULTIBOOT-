#include <jni.h>
#include <oboe/Oboe.h>

#include <chrono>
#include <thread>

#include "fifo.hpp"
#include "multicore.hpp"

namespace lab {
using Clock = std::chrono::steady_clock;
struct Sink final : oboe::AudioStreamDataCallback {
  AudioFifo pcm;
  bool silent=false; // immutable before stream starts
  oboe::DataCallbackResult onAudioReady(oboe::AudioStream*, void* data,
                                        int32_t frames) override {
    pcm.output(static_cast<float*>(data), frames, silent);
    return oboe::DataCallbackResult::Continue;
  }
};
struct Session {
  std::shared_ptr<Sink> sink = std::make_shared<Sink>();
  Ring<Event, 512> events;
  std::atomic<bool> stop{false};
  std::atomic<long long> blocks{0}, late{0}, worst{0}, total{0}, xruns{-1},
      buffer{0}, api{0}, workerCount{0}, activeGates{0}, zeroMix{0},
      elapsedUs{0}, latencyUs{-1}, fifoFrames{-1}, windowUs{-1}, windowLate{-1};
  std::array<std::atomic<long long>,ProfileCount> scheduleStats{};
  std::atomic<uint64_t> profileSeq{0};
  void publishProfile(const MultiRack& rack){long long v[ProfileCount];rack.profile(v);profileSeq.fetch_add(1,std::memory_order_acq_rel);for(int i=0;i<ProfileCount;i++)scheduleStats[i].store(v[i],std::memory_order_relaxed);profileSeq.fetch_add(1,std::memory_order_release);}
  static constexpr int Bins=257, BinUs=100;
  std::array<std::atomic<long long>,Bins> hist{};
  long long p99() const {
    long long n=0;for(auto& x:hist)n+=x.load(std::memory_order_relaxed);
    if(!n)return -1;
    long long k=(n*99+99)/100,seen=0;
    for(int i=0;i<Bins;++i){seen+=hist[i].load(std::memory_order_relaxed);if(seen>=k)return i==Bins-1?std::max<long long>(Bins*BinUs,worst.load()/1000):(i+1)*BinUs;}
    return -1;
  }
  Session(){for(auto& x:hist)x.store(0,std::memory_order_relaxed);for(auto& x:scheduleStats)x.store(-1,std::memory_order_relaxed);}
  bool sweep = false;
  int run(const Bytes& raw, const Bytes& aot, int tracks, bool test,int workers,bool silent,int profile) {
    if(tracks!=1&&tracks!=2&&tracks!=4&&tracks!=8&&tracks!=16&&tracks!=32)return 1;
    if(workers<0||workers>8||profile<0||profile>2)return 1;
    MultiRack rack;
    if (!rack.open(raw, aot, tracks,workers,true,profile,true)) return 1;
    publishProfile(rack);
    workerCount=rack.workerCount();sink->silent=silent;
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
    auto last = Clock::now();const auto sessionStart=last;long long intervalTotal=0,intervalLate=0,intervalCount=0;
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
      hist[std::min<long long>(Bins-1,ns/1000/BinUs)]++;
      activeGates=rack.activeGates;zeroMix+=rack.skippedMix;
      intervalTotal+=ns;intervalLate+=ns>5333333;intervalCount++;
      elapsedUs=std::chrono::duration_cast<std::chrono::microseconds>(last-sessionStart).count();
      if(intervalCount>=188){windowUs=intervalTotal/intervalCount/1000;windowLate=intervalLate;intervalTotal=intervalLate=intervalCount=0;}
      blocks = b + 1;
      if (b == 2 && stream->requestStart() != oboe::Result::OK) {
        result = 4;
        break;
      }
      if (test && b + 1 == 46060) break;
      if ((b & 63) == 63) {
        publishProfile(rack);
        auto x = stream->getXRunCount();
        if (x) xruns = x.value();
        auto latency=stream->calculateLatencyMillis();
        latencyUs=latency&&std::isfinite(latency.value())&&latency.value()>=0?static_cast<long long>(latency.value()*1000):-1;
        fifoFrames=sink->pcm.size()*Frames;
      }
    }
    publishProfile(rack);
    auto x = stream->getXRunCount();
    if (x) xruns = x.value();
    fifoFrames=sink->pcm.size()*Frames;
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
 jboolean test,jint workers,jboolean silent,jint profile) {
  auto raw = copyBytes(env, data);
  if (env->ExceptionCheck()) return 1;
  auto code = copyBytes(env, aot);
  if (env->ExceptionCheck()) return 1;
  return session(h)->run(raw, code, tracks, test,workers,silent,profile);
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
                  s.api.load(),
                  s.workerCount.load(), s.activeGates.load(), s.zeroMix.load(),
                  s.elapsedUs.load(), s.latencyUs.load(), s.fifoFrames.load(),
                  static_cast<jlong>(s.sink->pcm.callbackFrames.load()),
                  s.p99(),s.windowUs.load(),s.windowLate.load()};
  if(env->GetArrayLength(a)>=19)env->SetLongArrayRegion(a, 0, 19, data);
  if(env->GetArrayLength(a)>=19+ProfileCount){jlong profile[ProfileCount];for(int attempt=0;attempt<3;attempt++){auto before=s.profileSeq.load(std::memory_order_acquire);if(before&1)continue;for(int i=0;i<ProfileCount;i++)profile[i]=s.scheduleStats[i].load(std::memory_order_relaxed);if(before==s.profileSeq.load(std::memory_order_acquire)){env->SetLongArrayRegion(a,19,ProfileCount,profile);break;}}}
}
