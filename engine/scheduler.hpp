#pragma once
#include <algorithm>
#include <array>
#include <cstdint>
#include <chrono>
#include <fstream>
#include <string>
#include <vector>
#include <cerrno>
#include <sched.h>
#include <sys/resource.h>
namespace lab {
constexpr int MaxLanes=8, MaxTracks=32, ProfileHeader=18, LaneFields=22, ProfileCount=ProfileHeader+MaxLanes*LaneFields;
using SClock=std::chrono::steady_clock;
inline long long nsSince(SClock::time_point t){return std::chrono::duration_cast<std::chrono::nanoseconds>(SClock::now()-t).count();}
inline int recommendedWorkers(int n,int cpus){return n<=4?1:std::max(1,std::min(2,cpus-1));}
struct LanePlan {std::array<int,MaxTracks> ids{};int count=0;};
struct Plan {
 std::array<LanePlan,MaxLanes> lanes{};
 bool participates=false;
 Plan(int n,int w,int mode){
  participates=mode!=0&&w>1;
  for(int i=0;i<w;i++){
   auto& l=lanes[i];
   if(mode==0){for(int k=i*n/w;k<(i+1)*n/w;k++)l.ids[l.count++]=k;}
   else{for(int k=i;k<n;k+=w)l.ids[l.count++]=k;}
  }
 }
};
inline long long sysInteger(const std::string& path){
 std::ifstream in(path);long long n=-1;if(!(in>>n)||n<0)return -1;return n;
}
struct CpuDesc {int id=-1;long long freq=-1,capacity=-1;};
struct CpuTopology {
 std::array<CpuDesc,CPU_SETSIZE> ranked{};
 int count=1;bool known=false;uint64_t lowMask=0;
 static CpuTopology detect(){
  CpuTopology t;cpu_set_t mask;CPU_ZERO(&mask);
  if(sched_getaffinity(0,sizeof(mask),&mask)!=0)return t;
  t.count=0;t.known=true;
  for(int i=0;i<CPU_SETSIZE;i++)if(CPU_ISSET(i,&mask)){
   auto& c=t.ranked[t.count++];c.id=i;
   std::string prefix="/sys/devices/system/cpu/cpu"+std::to_string(i);
   c.freq=sysInteger(prefix+"/cpufreq/cpuinfo_max_freq");c.capacity=sysInteger(prefix+"/cpu_capacity");
   if(i<64)t.lowMask|=uint64_t(1)<<i;
  }
  if(!t.count){t.count=1;t.known=false;}
  std::sort(t.ranked.begin(),t.ranked.begin()+t.count,[](const CpuDesc& a,const CpuDesc& b){
   if(a.capacity!=b.capacity)return a.capacity>b.capacity;
   if(a.freq!=b.freq)return a.freq>b.freq;
   return a.id<b.id;
  });
  return t;
 }
};
struct LaneInfo {
 long long tracks=0,target=-1,firstCpu=-1,lastCpu=-1,mask=-1,allowed=-1,affinityError=-1,nice=-999,freq=-1,capacity=-1;
 void setup(const CpuTopology& topo,int targetCpu,int n){
  tracks=n;target=targetCpu;
  cpu_set_t original;CPU_ZERO(&original);bool hadOriginal=sched_getaffinity(0,sizeof(original),&original)==0;
  if(target>=0){
   if(!hadOriginal||!CPU_ISSET(target,&original))affinityError=EINVAL;
   else{cpu_set_t set;CPU_ZERO(&set);CPU_SET(target,&set);affinityError=sched_setaffinity(0,sizeof(set),&set)==0?0:errno;}
  }
  firstCpu=lastCpu=sched_getcpu();
  cpu_set_t set;CPU_ZERO(&set);
  if(sched_getaffinity(0,sizeof(set),&set)==0){
   allowed=CPU_COUNT(&set);uint64_t bits=0;for(int i=0;i<64;i++)if(CPU_ISSET(i,&set))bits|=uint64_t(1)<<i;mask=static_cast<long long>(bits);
   if(target>=0&&affinityError==0&&(!CPU_ISSET(target,&set)||allowed!=1))affinityError=EAGAIN;
  }else if(target>=0&&affinityError==0)affinityError=errno;
  if(target>=0&&affinityError!=0&&hadOriginal){(void)sched_setaffinity(0,sizeof(original),&original);CPU_ZERO(&set);if(sched_getaffinity(0,sizeof(set),&set)==0){allowed=CPU_COUNT(&set);uint64_t bits=0;for(int i=0;i<64;i++)if(CPU_ISSET(i,&set))bits|=uint64_t(1)<<i;mask=static_cast<long long>(bits);}firstCpu=lastCpu=sched_getcpu();}
  errno=0;int pri=getpriority(PRIO_PROCESS,0);if(!errno)nice=pri;
  for(int i=0;i<topo.count&&topo.known;i++)if(topo.ranked[i].id==firstCpu){freq=topo.ranked[i].freq;capacity=topo.ranked[i].capacity;break;}
 }
 void exportTo(long long* a)const{a[0]=tracks;a[1]=target;a[2]=firstCpu;a[3]=lastCpu;a[4]=mask;a[5]=allowed;a[6]=affinityError;a[7]=nice;a[8]=freq;a[9]=capacity;}
};
struct Metric {
 static constexpr int Bins=257;std::array<uint64_t,Bins> histogram{};uint64_t count=0;long long sum=0,maximum=0;
 void add(long long ns){ns=std::max(0LL,ns);++count;sum+=ns;maximum=std::max(maximum,ns);++histogram[std::min<long long>(Bins-1,ns/100000)];}
 long long meanUs()const{return count?sum/(long long)count/1000:-1;}
 long long maxUs()const{return count?maximum/1000:-1;}
 long long p99Us()const{if(!count)return -1;uint64_t target=(count*99+99)/100,seen=0;for(int i=0;i<Bins;i++){seen+=histogram[i];if(seen>=target)return i==Bins-1?std::max<long long>(Bins*100,(maximum+999)/1000):(i+1)*100;}return -1;}
 void write(long long* a)const{a[0]=meanUs();a[1]=maxUs();a[2]=p99Us();}
};
struct LaneTiming {long long event=0,render=0,wake=0,job=0;};
struct LaneStats {Metric event,render,wake,job;void add(const LaneTiming& t){event.add(t.event);render.add(t.render);wake.add(t.wake);job.add(t.job);}void write(long long* a)const{event.write(a);render.write(a+3);wake.write(a+6);job.write(a+9);}};
}
