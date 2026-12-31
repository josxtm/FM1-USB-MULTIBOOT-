#include <jni.h>
#include <oboe/Oboe.h>

#include <chrono>
#include <thread>

#include "fifo.hpp"
#include "multicore.hpp"
#include "trace6.hpp"
#include "score6.hpp"
#include "legacy050.hpp"
#include "audition07.hpp"

namespace lab {
using Clock = std::chrono::steady_clock;
constexpr int RTHeader=45,RTCount=RTHeader+Tracks*2;
struct Sink final : oboe::AudioStreamDataCallback {
  AudioFifo pcm;
  bool silent=false,observed=false,tracing=false;
  TraceClock::time_point origin{};
  TraceWriter<CallbackFields> trace;
  std::atomic<uint32_t> gapEpoch{0},activeCallback{0};
  std::atomic<uint64_t> traceNs{0},traceMaxNs{0},stopGaps{0};
  std::atomic<bool> stopPhase{false};
  uint32_t cbId=0;
  uint64_t audibleCap=0;
  std::atomic<uint64_t> audibleFrames{0};
  void capAudition(float* dst,int frames){
    if(!audibleCap||silent)return;
    uint64_t used=audibleFrames.load(std::memory_order_relaxed);
    int allowed=auditionAllowed(audibleCap,used,ns6(origin,Clock::now()),frames);
    if(allowed<frames)std::fill_n(dst+allowed*2,(frames-allowed)*2,0.f);
    audibleFrames.store(used+allowed,std::memory_order_relaxed);
  }
  oboe::DataCallbackResult onAudioReady(oboe::AudioStream*, void* data,int32_t frames) override {
    if(frames<=0)return oboe::DataCallbackResult::Continue;
    if(!observed){pcm.output(static_cast<float*>(data),frames,silent);capAudition(static_cast<float*>(data),frames);return oboe::DataCallbackResult::Continue;}
    activeCallback.fetch_add(1,std::memory_order_relaxed);
    auto begin=tracing?Clock::now():Clock::time_point{};
    ConsumeDetail detail;pcm.outputObserved(static_cast<float*>(data),frames,silent,detail);capAudition(static_cast<float*>(data),frames);
    bool ending=stopPhase.load(std::memory_order_acquire);if(ending&&detail.missing)stopGaps.fetch_add(1,std::memory_order_relaxed);
    auto epoch=detail.missing?gapEpoch.fetch_add(1,std::memory_order_release)+1:gapEpoch.load(std::memory_order_relaxed);
    if(tracing){
      auto end=Clock::now();
      trace.record({cbId++,stamp6(origin,begin),stamp6(origin,end),uint32_t(frames),detail.valid,detail.missing,detail.depthBefore,detail.depthAfter,detail.first,detail.last,detail.offsetBefore,detail.offsetAfter,uint32_t(detail.cumulative),epoch,uint32_t(silent)|(ending?2u:0u)},epoch);
      auto ns=uint64_t(ns6(end,Clock::now()));traceNs.fetch_add(ns,std::memory_order_relaxed);if(ns>traceMaxNs.load(std::memory_order_relaxed))traceMaxNs.store(ns,std::memory_order_relaxed);
    }
    activeCallback.fetch_sub(1,std::memory_order_release);
    return oboe::DataCallbackResult::Continue;
  }
};
struct Session {
  std::shared_ptr<Sink> sink = std::make_shared<Sink>();
  std::unique_ptr<LegacySession050> legacyOwner;
  std::atomic<LegacySession050*> legacy{nullptr};
  Ring<Event, 512> events;
  std::atomic<bool> stop{false};
  std::atomic<long long> blocks{0}, late{0}, worst{0}, total{0}, xruns{-1},
      buffer{0}, api{0}, workerCount{0}, activeGates{0}, zeroMix{0},
      elapsedUs{0}, latencyUs{-1}, fifoFrames{-1}, windowUs{-1}, windowLate{-1};
  std::array<std::atomic<long long>,ProfileCount> scheduleStats{};
  std::atomic<uint64_t> profileSeq{0};
  void publishProfile(const MultiRack& rack){long long v[ProfileCount];rack.profile(v);profileSeq.fetch_add(1,std::memory_order_acq_rel);for(int i=0;i<ProfileCount;i++)scheduleStats[i].store(v[i],std::memory_order_relaxed);profileSeq.fetch_add(1,std::memory_order_release);}
  std::array<std::atomic<long long>,RTCount> realtime{};
  TraceWriter<ProducerFields> producerTrace;
  std::atomic<bool> traceReady{false};
  Metric cycleMetric,busyMetric;
  long long fullPolls=0,waitReq=0,waitActual=0,waitMax=0,profCalls=0,profSum=0,profMax=0,queryCalls=0,querySum=0,queryMax=0,traceSum=0,traceMax=0,gateMax=0,gateSum=0,stressIssued=0;
  int minDepth=1024,maxDepth=0,lastDepth=-1;
  long long stopRequestedUs=-1;
  std::array<long long,Tracks> gateTrackMax{},gateTrackSum{};
  void publishRT(int policy,int workload,bool trace,const Score6& score,int tracks,bool finished){
    long long v[RTCount];std::fill(v,v+RTCount,-1);
    v[0]=policy;v[1]=workload;v[2]=trace;v[3]=producerTrace.total();v[4]=producerTrace.stored();v[5]=producerTrace.dropped();
    if(finished&&traceReady){v[6]=sink->trace.total();v[7]=sink->trace.stored();v[8]=sink->trace.dropped();}
    cycleMetric.write(v+9);busyMetric.write(v+12);v[15]=fullPolls;v[16]=waitReq/1000;v[17]=waitActual/1000;v[18]=waitMax/1000;v[19]=profCalls;v[20]=profSum/1000;v[21]=profMax/1000;v[22]=queryCalls;v[23]=querySum/1000;v[24]=queryMax/1000;v[25]=traceSum/1000;v[26]=traceMax/1000;v[27]=sink->traceNs.load()/1000;v[28]=sink->traceMaxNs.load()/1000;
    v[29]=sink->observed?static_cast<long long>(sink->pcm.consumedValid.load()):-1;v[30]=lastDepth<0?-1:minDepth;v[31]=lastDepth<0?-1:maxDepth;v[32]=lastDepth;
    v[33]=workload?score.noteOn:stressIssued;v[34]=score.noteOff;v[35]=score.automation;v[36]=gateMax;v[37]=gateSum;v[38]=cycleMetric.count;v[39]=traceReady?1:0;v[40]=blocks.load();v[41]=stopRequestedUs;v[42]=sink->observed?static_cast<long long>(sink->stopGaps.load()):-1;v[43]=sink->audibleCap?static_cast<long long>(sink->audibleFrames.load()):-1;v[44]=sink->audibleCap?static_cast<long long>(sink->audibleCap):-1;
    for(int i=0;i<tracks;i++){v[RTHeader+2*i]=gateTrackMax[i];v[RTHeader+2*i+1]=gateTrackSum[i];}
    for(int i=0;i<RTCount;i++)realtime[i].store(v[i],std::memory_order_relaxed);
  }
  static constexpr int Bins=257, BinUs=100;
  std::array<std::atomic<long long>,Bins> hist{};
  long long p99() const {
    long long n=0;for(auto& x:hist)n+=x.load(std::memory_order_relaxed);
    if(!n)return -1;
    long long k=(n*99+99)/100,seen=0;
    for(int i=0;i<Bins;++i){seen+=hist[i].load(std::memory_order_relaxed);if(seen>=k)return i==Bins-1?std::max<long long>(Bins*BinUs,worst.load()/1000):(i+1)*BinUs;}
    return -1;
  }
  Session(){for(auto& x:hist)x.store(0,std::memory_order_relaxed);for(auto& x:scheduleStats)x.store(-1,std::memory_order_relaxed);for(auto& x:realtime)x.store(-1,std::memory_order_relaxed);}
  bool sweep = false;
  int run(const Bytes& raw,const Bytes& aot,int tracks,bool test,int workers,bool silent,int profile,int policy,int workload,bool trace,int maxBlocks) {
    if(tracks!=1&&tracks!=2&&tracks!=4&&tracks!=8&&tracks!=16&&tracks!=32)return 1;
    if(workers<0||workers>8||profile<0||profile>2||policy<0||policy>2||workload<0||workload>1||(!test&&(workload||trace))||(test&&(maxBlocks<1||maxBlocks>46060)))return 1;
    if(policy==2){
      if(!test||workload||trace||!silent||profile!=1||maxBlocks!=46060||tracks!=8||workers!=2)return 1;
      legacyOwner=std::make_unique<LegacySession050>();auto* ref=legacyOwner.get();legacy.store(ref,std::memory_order_release);
      if(stop.load())ref->stop=true;
      return ref->run(raw,aot,tracks,true,workers,true,profile);
    }
    MultiRack rack;Score6 score(tracks);
    if(!rack.open(raw,aot,tracks,workers,true,profile,true))return 1;
    workerCount=rack.workerCount();sink->silent=silent;
    sink->observed=policy==1||trace;sink->tracing=trace;
    if(test&&!silent&&workload==1&&maxBlocks<=2625)sink->audibleCap=uint64_t(maxBlocks)*Frames;
    if(trace){producerTrace.init();sink->trace.init();}
    publishProfile(rack);publishRT(policy,workload,trace,score,tracks,false);
    if(stop)return 0;
    if(test&&!workload)for(int i=0;i<tracks;i++)for(int k=0;k<16;k++){if(!rack.event({144,60+k-i,94.f,i}))return 3;++stressIssued;}
    oboe::AudioStreamBuilder builder;
    builder.setDirection(oboe::Direction::Output)->setPerformanceMode(oboe::PerformanceMode::LowLatency)->setSharingMode(oboe::SharingMode::Shared)->setFormat(oboe::AudioFormat::Float)->setSampleRate(48000)->setChannelCount(2)->setDataCallback(sink);
    std::shared_ptr<oboe::AudioStream> stream;
    if(builder.openStream(stream)!=oboe::Result::OK)return 2;
    if(stream->getSampleRate()!=48000||stream->getChannelCount()!=2||stream->getFormat()!=oboe::AudioFormat::Float){stream->close();return 2;}
    stream->setBufferSizeInFrames(2*stream->getFramesPerBurst());buffer=stream->getBufferSizeInFrames();api=stream->getAudioApi()==oboe::AudioApi::AAudio?1:2;
    int result=0;
    auto last=Clock::now(),sessionStart=last,previousCommit=last;sink->origin=sessionStart;
    long long intervalTotal=0,intervalLate=0,intervalCount=0,lastRender=0,localReq=0,localActual=0,localProfile=0,localQuery=0,previousTraceNs=0;
    long long profAt=0,queryAt=0;
    auto profileWork=[&](long long b){auto t=Clock::now();publishProfile(rack);publishRT(policy,workload,trace,score,tracks,false);auto n=ns6(t,Clock::now());++profCalls;profSum+=n;profMax=std::max(profMax,n);localProfile+=n;profAt=b;};
    auto queryWork=[&](long long b){auto t=Clock::now();auto x=stream->getXRunCount();if(x)xruns=x.value();auto latency=stream->calculateLatencyMillis();latencyUs=latency&&std::isfinite(latency.value())&&latency.value()>=0?static_cast<long long>(latency.value()*1000):-1;fifoFrames=sink->observed?sink->pcm.producerDepth():sink->pcm.size()*Frames;auto n=ns6(t,Clock::now());++queryCalls;querySum+=n;queryMax=std::max(queryMax,n);localQuery+=n;queryAt=b;};
    while(!stop.load(std::memory_order_relaxed)){
      Block* out=sink->pcm.reserve();
      if(!out){
        if(Clock::now()-last>std::chrono::seconds(2)){result=5;break;}
        if(policy==1){
          long long b=blocks.load();uint32_t depth=sink->pcm.producerDepth();
          // Move periodic expensive observation into confirmed buffered slack.
          if(depth>=3*Frames){if(b-profAt>=256)profileWork(b);if(b-queryAt>=512&&sink->pcm.producerDepth()>=3*Frames)queryWork(b);}
          if(sink->pcm.reserve())continue; // do not sleep after slack work freed a slot
          auto req=lastRender>4000000?150:350;auto t=Clock::now();
          std::this_thread::sleep_for(std::chrono::microseconds(req));
          auto actual=ns6(t,Clock::now());++fullPolls;waitReq+=req*1000;waitActual+=actual;waitMax=std::max(waitMax,actual-req*1000);localReq+=req*1000;localActual+=actual;
        }else if(trace){
          auto t=Clock::now();std::this_thread::sleep_for(std::chrono::microseconds(500));auto actual=ns6(t,Clock::now());++fullPolls;waitReq+=500000;waitActual+=actual;waitMax=std::max(waitMax,actual-500000);localReq+=500000;localActual+=actual;
        }else std::this_thread::sleep_for(std::chrono::microseconds(500));
        continue;
      }
      auto begin=Clock::now();
      uint32_t depthPre=sink->observed?sink->pcm.producerDepth():NA6,external=0;
      for(int i=0;i<64;i++){auto e=events.peek();if(!e)break;++external;if(e->type==1)sweep=e->value!=0;else if(!rack.event(*e))result=3;events.pop();}
      auto b=blocks.load();uint64_t priorEvents=score.events;
      if(workload&&!score.tick(b,[&](Event e){return rack.event(e);}))result=3;
      if(sweep&&!rack.event({0,10,4200.f+4000.f*std::sin(float(b)*.00838f)}))result=3;
      auto eventEnd=trace?Clock::now():Clock::time_point{};
      if(result||!rack.mix(*out)){result=3;break;}
      auto renderEnd=trace?Clock::now():Clock::time_point{};
      sink->pcm.commit();last=Clock::now();lastRender=ns6(begin,last);
      long long ns=lastRender;
      total+=ns;if(ns>worst)worst=ns;if(ns>5333333)late++;hist[std::min<long long>(Bins-1,ns/1000/BinUs)]++;
      activeGates=rack.activeGates;zeroMix+=rack.skippedMix;
      intervalTotal+=ns;intervalLate+=ns>5333333;intervalCount++;
      elapsedUs=std::chrono::duration_cast<std::chrono::microseconds>(last-sessionStart).count();
      if(intervalCount>=188){windowUs=intervalTotal/intervalCount/1000;windowLate=intervalLate;intervalTotal=intervalLate=intervalCount=0;}
      blocks=b+1;
      long long cycleNs=b?ns6(previousCommit,last):0;previousCommit=last;
      uint32_t depthPost=sink->observed?sink->pcm.producerDepth():NA6;
      if(sink->observed){
        if(b){cycleMetric.add(cycleNs);busyMetric.add(std::max(0LL,cycleNs-localActual));}
        lastDepth=int(depthPost);minDepth=std::min(minDepth,lastDepth);maxDepth=std::max(maxDepth,lastDepth);
        gateMax=std::max(gateMax,(long long)rack.activeGates);gateSum+=rack.activeGates;
        for(int i=0;i<tracks;i++){int g=rack.trackGates(i);gateTrackMax[i]=std::max(gateTrackMax[i],(long long)g);gateTrackSum[i]+=g;}
      }
      if(b==2&&stream->requestStart()!=oboe::Result::OK){result=4;break;}
      if(policy==0&&(b&63)==63){
        if(trace){profileWork(b+1);queryWork(b+1);}
        else{publishProfile(rack);auto x=stream->getXRunCount();if(x)xruns=x.value();auto latency=stream->calculateLatencyMillis();latencyUs=latency&&std::isfinite(latency.value())&&latency.value()>=0?static_cast<long long>(latency.value()*1000):-1;fifoFrames=sink->pcm.size()*Frames;}
      }
      if(policy==1){ // bounded telemetry delay even if no buffered slack develops
        if(b+1-profAt>=1024)profileWork(b+1);
        if(b+1-queryAt>=1024)queryWork(b+1);
      }
      if(trace){
        auto t=Clock::now();uint32_t epoch=sink->gapEpoch.load(std::memory_order_acquire);
        std::array<uint32_t,ProducerFields> rec;rec.fill(NA6);
        rec[0]=uint32_t(b);rec[1]=stamp6(sessionStart,begin);rec[2]=stamp6(sessionStart,eventEnd);rec[3]=stamp6(sessionStart,renderEnd);rec[4]=stamp6(sessionStart,last);rec[5]=b?us6(cycleNs):NA6;rec[6]=us6(localReq);rec[7]=us6(localActual);rec[8]=us6(localProfile);rec[9]=us6(localQuery);rec[10]=stamp6(sessionStart,t);rec[11]=depthPre;rec[12]=depthPost;rec[13]=uint32_t(sink->pcm.consumedValid.load());rec[14]=epoch;rec[15]=uint32_t(external+score.events-priorEvents);rec[16]=rack.activeGates;rec[17]=us6(rack.dispatchNs());rec[18]=us6(rack.barrierNs());rec[19]=us6(rack.mixNs());
        for(int i=0;i<rack.workerCount();i++){auto m=rack.timing(i);rec[20+i*3]=us6(m.event);rec[21+i*3]=us6(m.render);rec[22+i*3]=us6(m.wake);}
        rec[44]=policy;rec[45]=workload;rec[46]=us6(previousTraceNs);rec[47]=uint32_t(sink->pcm.callbackFrames.load());producerTrace.record(rec,epoch);
        previousTraceNs=ns6(t,Clock::now());traceSum+=previousTraceNs;traceMax=std::max(traceMax,previousTraceNs);
      }
      localReq=localActual=localProfile=localQuery=0;
      if(test&&b+1==maxBlocks)break;
    }
    // Reference retains 0.5.0 final observation order. Candidate requests
    // stop immediately, avoiding a final producer-side profiling delay.
    // Count all gaps, including the marked stop phase; never subtract them.
    stopRequestedUs=stamp6(sessionStart,Clock::now());sink->stopPhase.store(true,std::memory_order_release);
    if(policy==0){profileWork(blocks.load());queryWork(blocks.load());}
    stream->requestStop();
    if(policy==1){auto t=Clock::now();auto x=stream->getXRunCount();if(x)xruns=x.value();auto n=ns6(t,Clock::now());++queryCalls;querySum+=n;queryMax=std::max(queryMax,n);fifoFrames=sink->pcm.producerDepth();}
    auto closed=stream->close();
    if(policy==1)profileWork(blocks.load());
    if(trace&&closed==oboe::Result::OK&&sink->activeCallback.load(std::memory_order_acquire)==0)traceReady=true;
    publishRT(policy,workload,trace,score,tracks,true);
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
 jboolean test,jint workers,jboolean silent,jint profile,jint policy,jint workload,jboolean trace,jint maxBlocks) {
  try{auto raw=copyBytes(env,data);if(env->ExceptionCheck())return 1;auto code=copyBytes(env,aot);if(env->ExceptionCheck())return 1;return session(h)->run(raw,code,tracks,test,workers,silent,profile,policy,workload,trace,maxBlocks);}catch(...){return 3;}
}
FN(jbyteArray, traceNative)(JNIEnv* env,jclass,jlong h,jint kind){
  auto& s=*session(h);if(!s.traceReady.load()||(kind!=1&&kind!=2))return nullptr;
  std::vector<uint8_t> bytes;try{bytes=kind==1?s.producerTrace.bytes(1):s.sink->trace.bytes(2);}catch(...){return nullptr;}
  if(bytes.empty())return nullptr;auto a=env->NewByteArray(bytes.size());if(a)env->SetByteArrayRegion(a,0,bytes.size(),reinterpret_cast<const jbyte*>(bytes.data()));return a;
}
FN(jboolean, enqueue)(JNIEnv*, jclass, jlong h, jint kind, jint id, jfloat v) {
  auto& q = session(h)->events;
  auto e = q.reserve();
  if (!e) return JNI_FALSE;
  *e = {kind, id, v};
  q.commit();
  return JNI_TRUE;
}
FN(void, requestStop)(JNIEnv*, jclass, jlong h) {auto* s=session(h);s->stop=true;if(auto* ref=s->legacy.load(std::memory_order_acquire))ref->stop=true;}
FN(void, releaseSession)(JNIEnv*, jclass, jlong h) { delete session(h); }
FN(void, snapshot)(JNIEnv* env, jclass, jlong h, jlongArray a) {
  if(auto* ref=session(h)->legacy.load(std::memory_order_acquire)){
    auto& s=*ref;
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
    if(env->GetArrayLength(a)>=19+ProfileCount+RTCount){
      jlong rt[RTCount];std::fill(rt,rt+RTCount,-1);rt[0]=2;rt[1]=0;rt[2]=0;rt[39]=0;rt[40]=s.blocks.load();env->SetLongArrayRegion(a,19+ProfileCount,RTCount,rt);
    }return;
  }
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
  if(env->GetArrayLength(a)>=19+ProfileCount+RTCount){jlong rt[RTCount];for(int i=0;i<RTCount;i++)rt[i]=s.realtime[i].load(std::memory_order_relaxed);env->SetLongArrayRegion(a,19+ProfileCount,RTCount,rt);}

}
