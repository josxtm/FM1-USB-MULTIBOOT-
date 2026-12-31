#include "fifo.hpp"
#include "trace6.hpp"
#include <cassert>
#include <fstream>
#include <cstdio>
using namespace lab;
int main(int argc,char** argv){
 assert(argc==2);AudioFifo f;TraceWriter<ProducerFields> p;TraceWriter<CallbackFields> c;p.init();c.init();
 uint32_t epoch=0,prod=0,cb=0,nextP=0,nextC=16000,valid=0,missing=0;
 std::array<float,1024> dest{};
 // Virtual timestamps, not elapsed host/Android measurements. Inject producer
 // stall 400ms–455ms and callback bursts of 128/256/384 frames.
 for(uint32_t t=0;t<1000000;t+=100){
  if(t>=nextP&&!(t>=400000&&t<455000)){
   if(auto b=f.reserve()){auto d=f.producerDepth();b->fill(.5f);f.commit();std::array<uint32_t,ProducerFields> r{};r.fill(NA6);r[0]=prod++;r[1]=t;r[2]=t;r[3]=t;r[4]=t;r[11]=d;r[12]=f.producerDepth();r[13]=valid;r[14]=epoch;p.record(r,epoch);nextP=t+4500;}else nextP=t+150;
  }
  if(t>=nextC){int frames=std::array<int,3>{128,256,384}[cb%3];ConsumeDetail d;f.outputObserved(dest.data(),frames,true,d);valid+=d.valid;missing+=d.missing;if(d.missing)++epoch;c.record({cb++,t,t+10,uint32_t(frames),d.valid,d.missing,d.depthBefore,d.depthAfter,d.first,d.last,d.offsetBefore,d.offsetAfter,uint32_t(d.cumulative),epoch,1},epoch);nextC=t+uint32_t(frames*1000000LL/48000);}
 }
 assert(epoch>0&&missing==f.missing&&valid==f.consumedValid&&f.callbackFrames==valid+missing);
 assert(p.dropped()==0&&c.dropped()==0&&p.stored()>10&&c.stored()>10);
 for(int k=1;k<=2;k++){auto b=k==1?p.bytes(k):c.bytes(k);std::ofstream o(std::string(argv[1])+(k==1?"-producer.f6trace":"-callback.f6trace"),std::ios::binary);o.write((char*)b.data(),b.size());}
 printf("PASS deterministic jitter virtual fixture produced=%u callbacks=%u gaps=%u missing=%u valid=%u traces=%u/%u\n",prod,cb,epoch,missing,valid,p.stored(),c.stored());
}
