#include <openssl/sha.h>
#include <chrono>
#include <cstdio>
#include <cstdlib>
#include <fstream>
#include <numeric>
#include <sstream>
#include "multicore.hpp"
#include "fifo.hpp"
using namespace lab;
using Clock=std::chrono::steady_clock;
void check(bool a,const char* why){if(!a){fprintf(stderr,"FAIL %s\n",why);exit(1);}}
Bytes pinned(const char* path,const char* hash){
 std::ifstream in(path,std::ios::binary);Bytes a((std::istreambuf_iterator<char>(in)),{});
 unsigned char d[32];SHA256(a.data(),a.size(),d);char h[65];for(int i=0;i<32;++i)sprintf(h+2*i,"%02x",d[i]);
 check(!strcmp(h,hash),"pin");return a;
}
template<class R> void notes(R& r){for(int i=0;i<r.count;++i)for(int k=0;k<16;++k)check(r.event({144,60+k-i,94.f,i}),"note");}
void compare(const Bytes& raw,const Bytes& aot,int n,int w){
 Rack stock;
 MultiRack seq,parallel;
 check(stock.open(raw,aot,n)&&seq.open(raw,aot,n,1,false)&&parallel.open(raw,aot,n,w,true),"open compare");
 Block a,b,c;double max=0,energy=0;int zeros=0,tails=0;
 auto both=[&](Event e){check(stock.event(e)&&seq.event(e)&&parallel.event(e),"event compare");};
 for(int k=0;k<256;++k){
  if(k==16){for(int i=0;i<n;++i)for(int note=0;note<16;++note)both({144,60+note-i,94.f,i});}
  if(k==40)both({0,10,1100});
  if(k==64)both({0,27,45});
  if(k==84)both({0,29,60});
  if(k==100){for(int i=0;i<n;++i)for(int note=0;note<16;++note)both({128,60+note-i,0.f,i});}
  if(k==180){both({144,72,94.f,n-1});}
  check(stock.mix(a)&&seq.mix(b)&&parallel.mix(c),"mix compare");
  for(int j=0;j<Samples;++j){energy+=double(a[j])*a[j];max=std::max({max,std::abs(double(a[j])-b[j]),std::abs(double(a[j])-c[j])});}
  zeros+=parallel.skippedMix;
  if(k>=100&&k<180&&parallel.activeGates==0&&std::any_of(c.begin(),c.end(),[](float v){return v!=0.f;}))++tails;
  if(k==20)check(parallel.activeGates==n*16,"admitted gates");
  if(k==130)check(parallel.activeGates==0,"released gates");
  if(k>=180)for(int i=0;i<n-1;++i)if(k==180){/* state may still contain tails, not false silence */}
 }
 printf("EQUIVALENCE %s tracks=%d workers=%d samples=%d max_abs=%.12g energy=%.9g skipped_zero_mix=%d tail_blocks=%d\n",aot.empty()?"Wasmi":"WAMR",n,w,256*Samples,max,energy,zeros,tails);
 check(energy>0&&max==0&&zeros>0&&tails>0,"differential exact or preserved tails");
}
void isolation(const Bytes& raw,const Bytes& aot){
 MultiRack r;check(r.open(raw,aot,32,4),"isolation open");
 Block out;
 check(r.event({144,60,94,31})&&r.mix(out),"isolated lane 31");
 check(r.activeGates==1,"one accepted gate");
 for(int i=0;i<31;++i)check(std::all_of(r.trackBlock(i).begin(),r.trackBlock(i).end(),[](float x){return x==0;}),"cross-talk");
 check(std::any_of(r.trackBlock(31).begin(),r.trackBlock(31).end(),[](float x){return x!=0;}),"lane output");
 check(!r.event({144,60,94,32})&&!r.event({144,128,94,31})&&!r.event({0,30,1,0}),"invalid event");
 check(r.event({128,60,0,31})&&r.mix(out)&&r.activeGates==0,"release");
 printf("PASS isolation 32 lanes, targeted accepted gates, invalid routes, release\n");
}
void bench(const Bytes& raw,const Bytes& aot,int n,int w,int blocks){
 MultiRack r;check(r.open(raw,aot,n,w),"benchmark open");notes(r);Block out;
 for(int i=0;i<32;++i)check(r.mix(out),"warm up");
 std::vector<long long> ns(blocks);int late=0;double peak=0;auto begin=Clock::now();
 for(auto& d:ns){auto t=Clock::now();check(r.mix(out),"bench mix");d=std::chrono::duration_cast<std::chrono::nanoseconds>(Clock::now()-t).count();late+=d>5333333;for(float v:out)peak=std::max(peak,std::abs(double(v)));}
 auto elapsed=std::chrono::duration_cast<std::chrono::microseconds>(Clock::now()-begin).count();
 std::sort(ns.begin(),ns.end());auto pct=[&](int p){return ns[(blocks*p+99)/100-1]/1000.;};
 check(peak>0&&r.activeGates==n*16,"benchmark signal and gates");
 printf("BENCH tracks=%d workers=%d gates=%d blocks=%d mean_us=%.2f p50_us=%.2f p99_us=%.2f max_us=%.2f late=%d elapsed_us=%lld peak=%.8f\n",n,w,r.activeGates,blocks,std::accumulate(ns.begin(),ns.end(),0.)/blocks/1000.,pct(50),pct(99),pct(100),late,(long long)elapsed,peak);
}
void silentTest(){
 AudioFifo normal,silent;for(auto* f:{&normal,&silent}){auto slot=f->reserve();check(slot!=nullptr,"reserve");slot->fill(.25f);f->commit();}
 std::array<float,600> a{},b{};
 normal.output(a.data(),300,false);silent.output(b.data(),300,true);
 check(std::all_of(b.begin(),b.end(),[](float x){return x==0;})&&a[0]==.25f&&normal.missing==silent.missing&&normal.gaps==silent.gaps&&normal.callbackFrames==silent.callbackFrames&&normal.size()==silent.size(),"final mute preserves consumption");
 puts("PASS silent output only; same FIFO/callback frames/gaps");
}
int main(int argc,char** argv){
 setbuf(stdout,nullptr);check(argc==4||argc==6,"bench4 FMX X86.aot blocks [tracks workers]");
 auto raw=pinned(argv[1],"b3be5876d7417a52ddba7a2691b94f1a7a0922fde2f205e704c1c975433671bb");
 auto aot=pinned(argv[2],"089f58a57273812df1bbe3b63eb47d62394e96004a3d397712ecb8118d25bfaf");
 int b=atoi(argv[3]);check(b>=1&&b<=46060,"block range");
 if(argc==6){bench(raw,aot,atoi(argv[4]),atoi(argv[5]),b);return 0;}
 silentTest();compare(raw,aot,4,2);compare(raw,aot,16,4);compare(raw,aot,32,4);compare(raw,{},2,2);isolation(raw,aot);
 for(int n:{4,8,16,32})for(int w:{1,2,4,8})if(w<=n)bench(raw,aot,n,w,b);
}
