#define main bench4_original_main
#include "bench4.cpp"
#undef main
#define MultiRack ReferenceRack050
#include "reference050.hpp"
#undef MultiRack
#include "score6.hpp"
#include "trace6.hpp"
void scoreCompare(const Bytes& raw,const Bytes& aot,int n,int w,int blocks,bool musical){
 Rack stock;ReferenceRack050 reference;MultiRack candidate;
 check(stock.open(raw,aot,n)&&reference.open(raw,aot,n,w,true,1)&&candidate.open(raw,aot,n,w,true,1),"open");
 Score6 score(n);Block a,b,c;double max=0,energy=0;uint64_t events=0;
 auto all=[&](Event e){++events;return stock.event(e)&&reference.event(e)&&candidate.event(e);};
 if(!musical)for(int t=0;t<n;t++)for(int k=0;k<16;k++)check(all({144,60+k-t,94.f,t}),"stress gates");
 for(int k=0;k<blocks;k++){
  if(musical)check(score.tick(k,all),"score events");
  else{if(k==20)check(all({0,10,1100}),"automation");if(k==40)for(int t=0;t<n;t++)for(int i=0;i<16;i++)check(all({128,60+i-t,0.f,t}),"release");if(k==90)check(all({144,72,94,n-1}),"retrigger");}
  check(stock.mix(a)&&reference.mix(b)&&candidate.mix(c),"mix");
  for(int j=0;j<Samples;j++){energy+=double(a[j])*a[j];max=std::max({max,std::abs(double(a[j])-b[j]),std::abs(double(a[j])-c[j])});}
 }
 check(max==0&&energy>0&&events>0,"exact nonzero");
 printf("EQ6 %s tracks=%d workers=%d workload=%s blocks=%d samples=%d events=%llu ons=%llu offs=%llu max_abs=%.12g energy=%.9g\n",aot.empty()?"Wasmi":"WAMR",n,w,musical?"score":"stress",blocks,blocks*Samples,(unsigned long long)events,(unsigned long long)score.noteOn,(unsigned long long)score.noteOff,max,energy);
}
void traceOverhead(bool observed,int count){
 AudioFifo f;TraceWriter<CallbackFields> tr;if(observed)tr.init();
 std::array<float,Frames*2> out{};auto begin=Clock::now();
 for(int i=0;i<count;i++){
  auto slot=f.reserve();check(slot!=nullptr,"reserve");slot->fill(.25f);f.commit();
  if(observed){auto t=Clock::now();ConsumeDetail d;f.outputObserved(out.data(),Frames,true,d);auto end=Clock::now();tr.record({uint32_t(i),stamp6(begin,t),stamp6(begin,end),Frames,d.valid,d.missing,d.depthBefore,d.depthAfter,d.first,d.last,d.offsetBefore,d.offsetAfter,uint32_t(d.cumulative),0,1},0);}
  else f.output(out.data(),Frames,true);
 }
 auto ns=ns6(begin,Clock::now());check(f.gaps==0&&f.missing==0&&out[0]==0&&f.callbackFrames==uint64_t(count)*Frames,"FIFO invariant");
 printf("TRACE_HOST observed=%d callbacks=%d mean_ns=%.2f stored=%u dropped=%u\n",observed,count,double(ns)/count,tr.stored(),tr.dropped());
}
int main(int argc,char** argv){
 setbuf(stdout,nullptr);check(argc==3,"bench6 FMX X86.aot");
 auto raw=pinned(argv[1],"b3be5876d7417a52ddba7a2691b94f1a7a0922fde2f205e704c1c975433671bb");
 auto aot=pinned(argv[2],"089f58a57273812df1bbe3b63eb47d62394e96004a3d397712ecb8118d25bfaf");
 silentTest();scoreCompare(raw,aot,16,2,128,false);scoreCompare(raw,aot,16,2,720,true);scoreCompare(raw,aot,32,2,720,true);scoreCompare(raw,{},2,2,100,true);
 for(bool enabled:{false,true,true,false})traceOverhead(enabled,100000);
}
