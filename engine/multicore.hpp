#pragma once
#include "rack.hpp"
#include "scheduler.hpp"
#include <condition_variable>
#include <mutex>
#include <thread>
#include <memory>

namespace lab {
// Fixed per-session track ownership. Reference profile 0 uses the original
// contiguous worker-only barrier; profiles 1/2 render one stripe on the
// coordinator (other stripes on persistent owner threads). No exec_env or
// instance migrates and no lock/IO/allocation enters the Oboe callback.
class MultiRack {
 struct Worker {std::thread thread;bool ready=false,opened=false,ok=false;LaneInfo info;LaneTiming timing;};
 std::array<Worker,MaxLanes> pool{};
 std::array<LaneStats,MaxLanes> laneStats{};
 std::array<Block,Tracks> rendered{};
 std::array<bool,Tracks> zero{};
 std::array<int,Tracks> gates{};
 static constexpr size_t Capacity=1024;
 std::array<Event,Capacity> events{};
 size_t pending=0;
 std::unique_ptr<Rack> serial;
 std::unique_ptr<Plan> plan;
 CpuTopology topo;
 std::mutex mutex,teardown;
 std::condition_variable start,done;
 uint64_t generation=0;int remaining=0,workers=0,requestedProfile=0,effectiveProfile=0;
 bool quitting=false,opened=false,optimize=true,profiling=true;
 SClock::time_point dispatchTime{};
 Metric dispatchMetric,barrierMetric,mixMetric,overheadMetric;
 long long serialEventNs=0;
 long long lastDispatch=0,lastBarrier=0,lastMix=0;
 bool renderOne(Rack& r,const LanePlan& lane){
  for(int i=0;i<lane.count;++i){
   const int track=lane.ids[i];auto& t=r.tracks[i];
   if(!t.render(rendered[track]))return false;
   gates[track]=int(t.gates.count());
   zero[track]=optimize&&gates[track]==0&&std::all_of(rendered[track].begin(),rendered[track].end(),[](float s){return s==0.f;});
  }
  return true;
 }
 bool runLane(Rack& r,int id,bool applyEvents){
  auto& w=pool[id];const auto& lane=plan->lanes[id];
  auto begin=profiling?SClock::now():SClock::time_point{};bool ok=true;
  if(applyEvents)for(size_t j=0;j<pending&&ok;++j){
   Event e=events[j];
   if(e.track<0)ok=r.event(e);
   else if(!plan->participates){int i=e.track-lane.ids[0];if(i>=0&&i<lane.count){e.track=i;ok=r.event(e);}}
   else if(e.track%workers==id){e.track/=workers;ok=r.event(e);}
  }
  auto renderStart=profiling?SClock::now():SClock::time_point{};
  if(ok)ok=renderOne(r,lane);
  if(profiling){
   auto end=SClock::now();
   w.timing.event=applyEvents?std::chrono::duration_cast<std::chrono::nanoseconds>(renderStart-begin).count():serialEventNs;
   w.timing.render=std::chrono::duration_cast<std::chrono::nanoseconds>(end-renderStart).count();
   w.timing.job=w.timing.event+w.timing.render;
   if((generation&63)==0)w.info.lastCpu=sched_getcpu();
  }
  return ok;
 }
 void threadMain(int id,const Bytes& raw,const Bytes& aot,int target){
  auto& w=pool[id];w.info.setup(topo,target,plan->lanes[id].count);
  std::unique_ptr<Rack> r;bool setup=false;
  try{r=std::make_unique<Rack>();setup=r->open(raw,aot,plan->lanes[id].count);}catch(...){setup=false;}
  {std::lock_guard<std::mutex> l(mutex);w.opened=setup;w.ready=true;done.notify_all();}
  if(!setup){std::lock_guard<std::mutex> l(teardown);r.reset();return;}
  uint64_t last=0;
  for(;;){
   {std::unique_lock<std::mutex> l(mutex);start.wait(l,[&]{return quitting||generation!=last;});if(quitting)break;last=generation;}
   if(profiling)w.timing.wake=nsSince(dispatchTime);
   bool ok=false;try{ok=runLane(*r,id,true);}catch(...){ok=false;}
   {std::lock_guard<std::mutex> l(mutex);w.ok=ok;if(--remaining==0)done.notify_one();}
  }
  {std::lock_guard<std::mutex> l(teardown);r.reset();}
 }
 void shutdown(){
  {std::lock_guard<std::mutex> l(mutex);quitting=true;start.notify_all();}
  for(auto& w:pool)if(w.thread.joinable())w.thread.join();
  serial.reset();opened=false;
 }
 public:
 int count=0,activeGates=0,skippedMix=0;
 MultiRack()=default;MultiRack(const MultiRack&)=delete;MultiRack& operator=(const MultiRack&)=delete;~MultiRack(){shutdown();}
 int workerCount()const{return workers;}
 int effectiveMode()const{return effectiveProfile;}
 bool open(const Bytes& raw,const Bytes& aot,int n,int requested,bool skipZero=true,int mode=0,bool measure=true){
  if(count||n<1||n>Tracks||requested<0||requested>MaxLanes||mode<0||mode>2)return false;
  topo=CpuTopology::detect();count=n;requestedProfile=mode;profiling=measure;optimize=skipZero;
  workers=std::max(1,std::min({n,requested?requested:recommendedWorkers(n,topo.count),std::max(1,topo.count-1)}));
  effectiveProfile=workers==1?0:mode;
  plan=std::make_unique<Plan>(n,workers,effectiveProfile);
  if(!aot.empty()&&!initRuntime())return false;
  bool local=workers==1||plan->participates;
  try{
   if(local){pool[0].info.setup(topo,-1,plan->lanes[0].count);serial=std::make_unique<Rack>();if(!serial->open(raw,aot,plan->lanes[0].count)){shutdown();return false;}}
   for(int w=local?1:0;w<workers;++w){
    // Pin only dedicated render threads. Coordinator and audio callback
    // retain inherited affinity; leave an available CPU unpinned.
    int target=effectiveProfile==2&&topo.known&&topo.count>=workers+1?topo.ranked[w-1].id:-1;
    pool[w].thread=std::thread([&,w,target]{threadMain(w,raw,aot,target);});
    std::unique_lock<std::mutex> l(mutex);done.wait(l,[&]{return pool[w].ready;});
    if(!pool[w].opened){l.unlock();shutdown();return false;}
   }
  }catch(...){shutdown();return false;}
  if(effectiveProfile==2){bool any=false;for(int i=1;i<workers;i++)any|=pool[i].info.affinityError==0;if(!any)effectiveProfile=1;}
  opened=true;return true;
 }
 bool event(Event e){
  if(!opened||e.track<-1||e.track>=count||e.key<0||!std::isfinite(e.value))return false;
  if(e.type==0){if(e.key>=30)return false;}
  else if((e.type!=128&&e.type!=144)||e.key>127||e.value<0||e.value>127||std::floor(e.value)!=e.value)return false;
  if(workers==1){auto t=profiling?SClock::now():SClock::time_point{};bool ok=serial->event(e);if(profiling)serialEventNs+=nsSince(t);return ok;}
  if(pending==Capacity)return false;events[pending++]=e;return true;
 }
 bool mix(Block& out){
  if(!opened)return false;
  long long dispatchNs=0,barrierNs=0;bool localOk=true;
  if(workers==1){
   ++generation;pool[0].timing.wake=0;
   if(!runLane(*serial,0,false))return false;
   serialEventNs=0;
  }else{
   auto t=profiling?SClock::now():SClock::time_point{};
   {std::lock_guard<std::mutex> l(mutex);remaining=workers-(plan->participates?1:0);dispatchTime=profiling?SClock::now():SClock::time_point{};++generation;if(remaining==1)start.notify_one();else start.notify_all();}
   if(profiling)dispatchNs=nsSince(t);
   if(plan->participates){pool[0].timing.wake=profiling?nsSince(dispatchTime):0;try{localOk=runLane(*serial,0,true);}catch(...){localOk=false;}}
   auto waitStart=profiling?SClock::now():SClock::time_point{};
   {std::unique_lock<std::mutex> l(mutex);done.wait(l,[&]{return remaining==0;});}
   if(profiling)barrierNs=nsSince(waitStart);
   pending=0;
   if(!localOk)return false;
   for(int w=plan->participates?1:0;w<workers;++w)if(!pool[w].ok)return false;
  }
  auto mixStart=profiling?SClock::now():SClock::time_point{};
  out.fill(0.f);activeGates=0;skippedMix=0;
  for(int i=0;i<count;++i){activeGates+=gates[i];if(zero[i]){++skippedMix;continue;}for(int j=0;j<Samples;++j)out[j]+=rendered[i][j];}
  float gain=.32f/count;for(float& x:out){if(!std::isfinite(x))return false;x=std::clamp(x*gain,-.32f,.32f);}
  if(profiling){
   auto t=SClock::now();mixMetric.add(std::chrono::duration_cast<std::chrono::nanoseconds>(t-mixStart).count());
   lastDispatch=dispatchNs;lastBarrier=barrierNs;lastMix=std::chrono::duration_cast<std::chrono::nanoseconds>(t-mixStart).count();
   dispatchMetric.add(dispatchNs);barrierMetric.add(barrierNs);
   for(int w=0;w<workers;w++)laneStats[w].add(pool[w].timing);
   overheadMetric.add(nsSince(t));
  }
  return true;
 }
 // Called by producer only, at block boundaries, never callback or UI thread.
 void profile(long long* a)const{
  std::fill(a,a+ProfileCount,-1);
  a[0]=requestedProfile;a[1]=effectiveProfile;a[2]=workers;a[3]=topo.count;a[4]=topo.known?static_cast<long long>(topo.lowMask):-1;
  dispatchMetric.write(a+5);barrierMetric.write(a+8);mixMetric.write(a+11);
  a[14]=overheadMetric.count?overheadMetric.sum/(long long)overheadMetric.count:-1;a[15]=overheadMetric.count?overheadMetric.maximum:-1;
  a[16]=dispatchMetric.count;a[17]=topo.known?1:0;
  for(int w=0;w<workers;w++){auto x=a+ProfileHeader+w*LaneFields;pool[w].info.exportTo(x);laneStats[w].write(x+10);}
 }
 int trackGates(int i)const{return gates.at(i);}
 long long dispatchNs()const{return lastDispatch;} long long barrierNs()const{return lastBarrier;} long long mixNs()const{return lastMix;}
 LaneTiming timing(int lane)const{return pool.at(lane).timing;}
 const Block& trackBlock(int i)const{return rendered.at(i);}
};
} // namespace lab
