#define main bench4_original_main
#include "bench4.cpp"
#undef main
#include "trace6.hpp"
void pace(const Bytes& raw,const Bytes& aot,int policy,int blocks){
 MultiRack rack;check(rack.open(raw,aot,16,2,true,1),"rack");notes(rack);
 AudioFifo f;std::atomic<bool> started{false},done{false};std::atomic<unsigned> callbacks{0};std::array<float,768> dst{};
 std::thread consumer([&]{
  while(!started.load(std::memory_order_acquire))std::this_thread::sleep_for(std::chrono::microseconds(100));
  auto next=Clock::now();unsigned k=0;
  while(true){
   int frames=std::array<int,3>{128,256,384}[k++%3];
   if(done.load(std::memory_order_acquire)){auto left=f.consumerDepth();if(!left)break;frames=std::min<int>(frames,left);}
   ConsumeDetail d;f.outputObserved(dst.data(),frames,true,d);callbacks++;
   next+=std::chrono::nanoseconds((long long)frames*1000000000/48000);
   std::this_thread::sleep_until(next);
  }
 });
 Metric render,cycle,wait,profile;long long lastRender=0,full=0,profAt=0;auto last=Clock::now();
 auto publish=[&](int b){auto t=Clock::now();long long r[ProfileCount];rack.profile(r);profile.add(ns6(t,Clock::now()));profAt=b;};
 for(int b=0;b<blocks;){
  auto out=f.reserve();
  if(!out){
   if(policy&&f.producerDepth()>=3*Frames&&b-profAt>=256)publish(b);
   if(policy&&f.reserve())continue;
   auto t=Clock::now();std::this_thread::sleep_for(std::chrono::microseconds(policy?(lastRender>4000000?150:350):500));wait.add(ns6(t,Clock::now()));++full;continue;
  }
  auto t=Clock::now();check(rack.mix(*out),"render");f.commit();auto end=Clock::now();lastRender=ns6(t,end);render.add(lastRender);
  if(b)cycle.add(ns6(last,end));last=end;
  ++b;if(b==3)started.store(true,std::memory_order_release);
  if((!policy&&b%64==0)||(policy&&b-profAt>=1024))publish(b);
 }
 done.store(true,std::memory_order_release);consumer.join();
 printf("PACED6 virtual_callback policy=%d blocks=%d calls=%u valid=%llu missing=%u gaps=%u render_mean_us=%lld p99_us=%lld cycle_mean_us=%lld cycle_p99_us=%lld full_waits=%lld wake_mean_us=%lld profile_calls=%llu profile_mean_us=%lld\n",policy,blocks,callbacks.load(),(unsigned long long)f.consumedValid.load(),f.missing.load(),f.gaps.load(),render.meanUs(),render.p99Us(),cycle.meanUs(),cycle.p99Us(),full,wait.meanUs(),(unsigned long long)profile.count,profile.meanUs());
}
int main(int argc,char** argv){
 setbuf(stdout,nullptr);check(argc==3,"pace6 FMX X86.aot");
 auto raw=pinned(argv[1],"b3be5876d7417a52ddba7a2691b94f1a7a0922fde2f205e704c1c975433671bb");
 auto aot=pinned(argv[2],"089f58a57273812df1bbe3b63eb47d62394e96004a3d397712ecb8118d25bfaf");
 pace(raw,aot,0,1000);pace(raw,aot,1,1000);
}
