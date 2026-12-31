#pragma once
#include "rack.hpp"
#include <condition_variable>
#include <mutex>
#include <thread>
#include <memory>

namespace lab {
// One coordinator owns this object. Each persistent worker creates, calls and
// destroys its own Rack (including Wasmi Host or WAMR module/instance/exec_env).
// No exec_env or linear-memory pointer moves to another thread. Startup is
// deliberately serialized; once admitted, jobs have an immutable event batch
// and separate output slots. A barrier precedes deterministic index-order mix.
class MultiRack {
  struct Worker {
    std::thread thread;
    bool ready = false, opened = false, ok = false;
  };
  std::array<Worker, Tracks> pool{};
  std::array<Block, Tracks> rendered{};
  std::array<bool, Tracks> zero{};
  std::array<int, Tracks> gates{};
  static constexpr size_t Capacity = 1024;
  std::array<Event, Capacity> events{};
  size_t pending = 0;
  std::unique_ptr<Rack> serial;
  std::mutex mutex,teardown;
  std::condition_variable start, done;
  uint64_t generation = 0;
  int remaining = 0, workers = 0;
  bool quitting = false, opened = false, optimize = true;
  bool renderOne(Rack& r, int first, int n) {
    for (int i = 0; i < n; ++i) {
      auto& t = r.tracks[i];
      if (!t.render(rendered[first+i])) return false;
      gates[first+i] = int(t.gates.count());
      // No skipping process(), even inactive tracks: delay/reverb, envelopes
      // and free-running DSP state are not certified quiescent by FMX ABI 1.
      // Only a verified exact-zero idle block can skip its addition to mix.
      zero[first+i] = optimize && gates[first+i] == 0 &&
          std::all_of(rendered[first+i].begin(),rendered[first+i].end(),
                      [](float s){return s==0.f;});
    }
    return true;
  }
  void threadMain(int id, int first, int n, const Bytes& raw, const Bytes& aot) {
    std::unique_ptr<Rack> r;
    bool setup=false;
    try {r=std::make_unique<Rack>();setup=r->open(raw,aot,n); } catch(...) { setup=false; }
    {
      std::lock_guard<std::mutex> l(mutex);
      pool[id].opened=setup;pool[id].ready=true;done.notify_all();
    }
    if(!setup){std::lock_guard<std::mutex> l(teardown);r.reset();return;}
    uint64_t last=0;
    for(;;) {
      {
        std::unique_lock<std::mutex> l(mutex);
        start.wait(l,[&]{return quitting||generation!=last;});
        if(quitting)break;
        last=generation;
      }
      bool ok=true;
      try {
        for(size_t j=0;j<pending && ok;++j) {
          Event e=events[j];
          if(e.track<0)ok=r->event(e);
          else if(e.track>=first&&e.track<first+n){e.track-=first;ok=r->event(e);}
        }
        if(ok)ok=renderOne(*r,first,n);
      } catch(...) { ok=false; }
      {
        std::lock_guard<std::mutex> l(mutex);
        pool[id].ok=ok;
        if(--remaining==0)done.notify_one();
      }
    }
    {std::lock_guard<std::mutex> l(teardown);r.reset();}
  }
  void shutdown() {
    {std::lock_guard<std::mutex> l(mutex);quitting=true;start.notify_all();}
    for(auto& w:pool)if(w.thread.joinable())w.thread.join();
    serial.reset();opened=false;
  }
 public:
  int count=0, activeGates=0, skippedMix=0;
  MultiRack()=default;
  MultiRack(const MultiRack&)=delete;
  MultiRack& operator=(const MultiRack&)=delete;
  ~MultiRack(){shutdown();}
  int workerCount() const { return workers; }
  bool open(const Bytes& raw,const Bytes& aot,int n,int requested,bool skipZero=true) {
    if(count||n<1||n>Tracks||requested<1||requested>Tracks)return false;
    count=n;workers=std::min(n,requested);optimize=skipZero;
    // WAMR init is process-wide. The first call occurs on the coordinator;
    // Rack::open establishes the per-worker thread env from its owner.
    if(!aot.empty()&&!initRuntime())return false;
    if(workers==1){
      try{serial=std::make_unique<Rack>();opened=serial->open(raw,aot,n);}
      catch(...){opened=false;}
      return opened;
    }
    try{
      for(int w=0;w<workers;++w){
        int first=w*n/workers,end=(w+1)*n/workers;
        pool[w].thread=std::thread([&,w,first,end]{threadMain(w,first,end-first,raw,aot);});
        std::unique_lock<std::mutex> l(mutex);
        done.wait(l,[&]{return pool[w].ready;});
        if(!pool[w].opened){l.unlock();shutdown();return false;}
      }
    }catch(...){shutdown();return false;}
    opened=true;return true;
  }
  bool event(Event e) {
    if(!opened||e.track<-1||e.track>=count||e.key<0||!std::isfinite(e.value))return false;
    if(e.type==0){if(e.key>=30)return false;}
    else if((e.type!=128&&e.type!=144)||e.key>127||e.value<0||e.value>127||std::floor(e.value)!=e.value)return false;
    if(serial)return serial->event(e);
    if(pending==Capacity)return false;
    events[pending++]=e;return true;
  }
  bool mix(Block& out) {
    if(!opened)return false;
    if(serial){
      if(!renderOne(*serial,0,count))return false;
    }else{
      std::unique_lock<std::mutex> l(mutex);
      remaining=workers;++generation;start.notify_all();
      done.wait(l,[&]{return remaining==0;});
      pending=0;
      for(int w=0;w<workers;++w)if(!pool[w].ok)return false;
    }
    out.fill(0.f);activeGates=0;skippedMix=0;
    // Fixed summation order and one gain/limiter exactly as stock Rack.
    for(int i=0;i<count;++i){
      activeGates+=gates[i];
      if(zero[i]){++skippedMix;continue;}
      for(int j=0;j<Samples;++j)out[j]+=rendered[i][j];
    }
    float gain=.32f/count;
    for(float& x:out){if(!std::isfinite(x))return false;x=std::clamp(x*gain,-.32f,.32f);}
    return true;
  }
  const Block& trackBlock(int i) const {return rendered.at(i);}
};
} // namespace lab
