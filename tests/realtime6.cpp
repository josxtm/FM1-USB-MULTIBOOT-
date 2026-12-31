#include "fifo.hpp"
#include "trace6.hpp"
#include "score6.hpp"
#include <cassert>
#include <cstdio>
#include <set>
#include <thread>
using namespace lab;
int main(){
 AudioFifo f;for(int i=0;i<4;i++){auto b=f.reserve();assert(b);b->fill(float(i+1));f.commit();}
 std::array<float,1600> out{};ConsumeDetail d;
 f.outputObserved(out.data(),100,false,d);
 assert(d.depthBefore==1024&&d.depthAfter==924&&d.valid==100&&d.missing==0&&d.first==0&&d.last==0&&f.producerDepth()==924);
 f.outputObserved(out.data(),700,true,d);assert(d.valid==700&&d.first==0&&d.last==3&&d.depthAfter==224&&out[0]==0);
 f.outputObserved(out.data(),300,false,d);assert(d.valid==224&&d.missing==76&&d.depthAfter==0&&f.gaps==1&&f.missing==76&&f.producerDepth()==0);
 puts("PASS variable callbacks, partial offset, exact depth, wrap, underflow, final mute");
 TraceWriter<4> w;w.init(128);for(unsigned i=0;i<120;i++){std::array<uint32_t,4> v{i,i*10,0,i>=70?1u:0u};w.record(v,i>=70?1u:0u);}
 auto b=w.bytes(1);assert(w.total()==120&&w.stored()>50&&w.dropped()==0&&b.size()==(10+w.stored()*4)*4);
 puts("PASS trace pre/post gap correlation and periodic samples");
 TraceWriter<4> small;small.init(2);for(unsigned i=0;i<130;i++)small.record({i,i,0,i},i);assert(small.stored()==2&&small.dropped()>0);
 puts("PASS bounded overflow explicit");
 for(int n:{16,32}){Score6 a(n),b2(n);uint64_t ea=0,eb=0;uint64_t hashA=0,hashB=0;
  auto acc=[](uint64_t& h,Event e){h=h*1099511628211ULL+uint64_t(e.type*100000+e.track*1000+e.key*2+int(e.value));return true;};
  for(unsigned k=0;k<2000;k++){assert(a.tick(k,[&](Event e){ea++;return acc(hashA,e);}));assert(b2.tick(k,[&](Event e){eb++;return acc(hashB,e);}));}
  assert(ea==eb&&hashA==hashB&&ea>100&&a.noteOn>0&&a.noteOff>0);printf("PASS score %d deterministic events=%llu hash=%llx\n",n,(unsigned long long)ea,(unsigned long long)hashA);
 }
}
