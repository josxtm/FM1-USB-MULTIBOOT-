#define main bench4_original_main
#include "bench4.cpp"
#undef main
void compare5(const Bytes& raw,const Bytes& aot,int n,int w,int mode){
 Rack original;MultiRack ref,newer;
 check(original.open(raw,aot,n)&&ref.open(raw,aot,n,w,true,0)&&newer.open(raw,aot,n,w,true,mode),"open A/B");
 Block a,b,c;double energy=0,max=0;int tails=0;
 auto all=[&](Event e){check(original.event(e)&&ref.event(e)&&newer.event(e),"events A/B");};
 for(int k=0;k<200;k++){
  if(k==8)for(int i=0;i<n;i++)for(int note=0;note<16;note++)all({144,60+note-i,94.f,i});
  if(k==16){all({0,10,1100});all({0,27,45,n-1});}
  if(k==30){all({0,29,60});all({128,60,0,0});all({144,60,84,0});}
  if(k==80)for(int i=0;i<n;i++)for(int note=0;note<16;note++)all({128,60+note-i,0.f,i});
  if(k==160){all({144,72,94,n-1});all({0,10,4200,n-1});}
  check(original.mix(a)&&ref.mix(b)&&newer.mix(c),"mix A/B");
  for(int j=0;j<Samples;j++){energy+=double(a[j])*a[j];max=std::max({max,std::abs(double(a[j])-b[j]),std::abs(double(a[j])-c[j])});}
  if(k==10)check(newer.activeGates==n*16,"gates");
  if(k>=80&&k<160&&newer.activeGates==0&&std::any_of(c.begin(),c.end(),[](float v){return v!=0.f;}))tails++;
  if(k==159)check(newer.activeGates==0,"released");
 }
 long long p[ProfileCount];newer.profile(p);check(max==0&&energy>0&&tails>0&&p[16]==200,"equivalence, real energy, tails, measured blocks");
 int tracks=0;for(int i=0;i<newer.workerCount();i++){auto q=p+ProfileHeader+i*LaneFields;tracks+=q[0];check(q[13]>=0&&q[16]>=0,"lane metrics");}
 check(tracks==n,"track ownership");
 printf("EQ5 %s tracks=%d workers=%d requested=%d effective=%d samples=%d max_abs=%.9g energy=%.9g tails=%d\n",aot.empty()?"Wasmi":"WAMR",n,newer.workerCount(),mode,newer.effectiveMode(),200*Samples,max,energy,tails);
}
void isolate5(const Bytes& raw,const Bytes& aot){
 MultiRack r;check(r.open(raw,aot,16,2,true,1),"isolation open");
 Block out;check(r.event({144,60,94,15})&&r.mix(out),"isolated 15");check(r.activeGates==1,"one gate");
 for(int i=0;i<15;i++)check(std::all_of(r.trackBlock(i).begin(),r.trackBlock(i).end(),[](float x){return x==0;}),"no cross-talk");
 check(!r.event({144,128,94,15})&&!r.event({144,60,94,16}),"reject invalid");
 check(r.event({128,60,0,15})&&r.mix(out)&&r.activeGates==0,"release");
 for(int i=0;i<1024;i++)check(r.event({0,10,float(1100+i%20),i%16}),"queue max");
 check(!r.event({0,10,1,0})&&r.mix(out)&&r.event({144,62,90,0})&&r.mix(out)&&r.activeGates==1,"overflow rejected, recovery");
 puts("PASS striped isolation, invalid routes, queue bound and recovery");
}
void bench5(const Bytes& raw,const Bytes& aot,int n,int w,int mode,int blocks,bool measure){
 MultiRack r;check(r.open(raw,aot,n,w,true,mode,measure),"bench open");notes(r);Block out;
 for(int i=0;i<24;i++)check(r.mix(out),"warm up");
 std::vector<long long> ns(blocks);int late=0;double peak=0;auto begin=Clock::now();
 for(auto& d:ns){auto t=Clock::now();check(r.mix(out),"bench mix");d=std::chrono::duration_cast<std::chrono::nanoseconds>(Clock::now()-t).count();late+=d>5333333;for(float v:out)peak=std::max(peak,std::abs(double(v)));}
 auto elapsed=std::chrono::duration_cast<std::chrono::microseconds>(Clock::now()-begin).count();
 std::sort(ns.begin(),ns.end());auto pct=[&](int p){return ns[(blocks*p+99)/100-1]/1000.;};
 check(peak>0&&r.activeGates==n*16,"real signal/gates");
 long long p[ProfileCount];r.profile(p);
 printf("BENCH5 tracks=%d workers=%d requested=%d effective=%d measure=%d gates=%d blocks=%d mean_us=%.2f p50_us=%.2f p99_us=%.2f max_us=%.2f late=%d elapsed_us=%lld peak=%.8f dispatch_mean_us=%lld barrier_mean_us=%lld mix_mean_us=%lld aggregation_ns=%lld\n",n,r.workerCount(),mode,r.effectiveMode(),measure,r.activeGates,blocks,std::accumulate(ns.begin(),ns.end(),0.)/blocks/1000.,pct(50),pct(99),pct(100),late,(long long)elapsed,peak,p[5],p[8],p[11],p[14]);
 for(int i=0;i<r.workerCount();i++){auto q=p+ProfileHeader+i*LaneFields;printf("LANE %d tracks=%lld target=%lld cpu_first=%lld cpu_last=%lld affinity_error=%lld nice=%lld max_freq_khz=%lld capacity=%lld event_mean=%lld render_mean=%lld render_p99=%lld wake_mean=%lld job_mean=%lld\n",i,q[0],q[1],q[2],q[3],q[6],q[7],q[8],q[9],q[10],q[13],q[15],q[16],q[19]);}
}
int main(int argc,char** argv){
 setbuf(stdout,nullptr);check(argc==4||argc==8,"bench5 FMX X86.aot blocks [tracks workers mode measure]");
 auto raw=pinned(argv[1],"b3be5876d7417a52ddba7a2691b94f1a7a0922fde2f205e704c1c975433671bb");
 auto aot=pinned(argv[2],"089f58a57273812df1bbe3b63eb47d62394e96004a3d397712ecb8118d25bfaf");
 int b=atoi(argv[3]);check(b>=1&&b<=46060,"block range");
 if(argc==8){bench5(raw,aot,atoi(argv[4]),atoi(argv[5]),atoi(argv[6]),b,atoi(argv[7]));return 0;}
 silentTest();compare5(raw,aot,8,2,1);compare5(raw,aot,16,2,1);compare5(raw,aot,16,2,2);compare5(raw,aot,16,4,1);compare5(raw,{},2,2,1);isolate5(raw,aot);
 // Targeted comparisons only. Alternating reference/optimized order for 16/2.
 bench5(raw,aot,8,2,0,b,true);bench5(raw,aot,8,2,1,b,true);
 bench5(raw,aot,16,2,0,b,true);bench5(raw,aot,16,2,1,b,true);bench5(raw,aot,16,2,2,b,true);
 bench5(raw,aot,16,2,1,b,false);bench5(raw,aot,16,2,1,b,true);bench5(raw,aot,16,4,1,b,true);
 bench5(raw,aot,32,2,1,std::min(b,100),true);
}
