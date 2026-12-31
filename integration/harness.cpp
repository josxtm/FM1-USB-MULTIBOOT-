#include "adapter07.hpp"
#include "../engine/score6.hpp"
#include <cstdio>
#include <cassert>
#include <thread>
#include <fstream>
#include <iostream>
using namespace lab;using namespace flow07;
#define MultiRack ReferenceRack050
#include "../engine/reference050.hpp"
#undef MultiRack
void check(bool b,const char* s){if(!b){fprintf(stderr,"FAIL %s\n",s);exit(1);}}
struct FaultHost {
 bool open(const Bytes&,const Bytes&,int,int,bool,int){return true;}
 bool event(Event){return true;}
 bool mix(Block& out){out.fill(0.7f);return false;}
};
Project example(){
 Project p;p.tracks=16;p.blocks=704;
 for(int t=0;t<p.tracks;t++){p.presets.push_back({t,10,float(1800+(t%4)*700)});p.presets.push_back({t,27,float(10+(t%4)*5)});}
 Score6 score(p.tracks);for(uint64_t b=0;b<p.blocks;b++)check(score.tick(b,[&](Event e){p.events.push_back({b,e});return true;}),"score");
 p.validate();return p;
}
int main(int argc,char** argv){
 setbuf(stdout,nullptr);
 if(argc==3&&std::string(argv[1])=="--generate"){std::ofstream f(argv[2],std::ios::binary);f<<example().serialize();check(bool(f),"generate");return 0;}
 check(argc==5,"harness FMX AOT project output-reopen");
 auto a=Admission::load(argv[1],argv[2],false);check(bool(a),"pinned import");
 try{auto bad=Admission::load(argv[1],argv[1],false);check(false,"wrong AOT");}catch(const std::exception&){puts("PASS wrong AOT pin rejects before host");}
 try{auto bad=Admission::load(argv[1],argv[2],true);check(false,"Wasmi supplied AOT");}catch(const std::exception&){puts("PASS Wasmi rejects AOT payload");}
 auto p=Project::read(argv[3]);check(p.serialize()==example().serialize(),"canonical project");
 {std::ofstream f(argv[4],std::ios::binary);f<<p.serialize();}
 check(Project::read(argv[4]).serialize()==p.serialize(),"persist/reopen");
 try{auto s=p.serialize();s.replace(s.find(FMX_PIN),64,std::string(64,'0'));auto q=Project::parse(s);check(false,"foreign pin");}catch(const std::exception&){puts("PASS project foreign pin rejects");}
 try{auto q=p;std::swap(q.events.front(),q.events.back());q.validate();check(false,"unordered events");}catch(const std::exception&){puts("PASS unordered events reject");}
 try{auto q=p;q.presets[0].value=999999;q.validate();check(false,"range reject");}catch(const std::exception&){puts("PASS parameter range rejects");}
 try{auto q=p;q.events.insert(q.events.begin(),{0,{128,127,0,0}});q.validate();check(false,"unknown release reject");}catch(const std::exception&){puts("PASS unknown note-off rejects");}
 try{auto q=p;q.tracks=33;q.validate();check(false,"range tracks");}catch(const std::exception&){puts("PASS lab resource limit");}
 Adapter<MultiRack> candidate(*a,p,2,1);Adapter<Rack> stock(*a,p,1,0);Adapter<ReferenceRack050> old(*a,p,2,1);
 check(candidate.start()&&stock.start()&&old.start(),"open independent");
 Block x,y,z;double energy=0,max=0;uint64_t samples=0;Block first{};
 for(unsigned b=0;b<p.blocks;b++){
  check(candidate.render(x)&&stock.render(y)&&old.render(z),"render");
  if(b==0)first=x;
  for(int i=0;i<Samples;i++){energy+=double(x[i])*x[i];max=std::max({max,std::abs(double(x[i])-y[i]),std::abs(double(x[i])-z[i])});}samples+=Samples;
 }
 check(candidate.position()==p.blocks&&candidate.eventCount()==p.events.size()+p.presets.size(),"event count position");
 check(candidate.stop()&&stock.stop()&&old.stop(),"release all");
 int tails=0;
 for(int i=0;i<80;i++){check(candidate.render(x)&&stock.render(y)&&old.render(z),"tail render");for(int k=0;k<Samples;k++){max=std::max({max,std::abs(double(x[k])-y[k]),std::abs(double(x[k])-z[k])});}if(std::any_of(x.begin(),x.end(),[](float v){return v!=0.f;}))tails++;samples+=Samples;}
 check(max==0&&energy>0&&tails>0,"A/B exact incl tails");
 printf("PASS project A/B samples=%llu max_abs=%.12g energy=%.9g tails=%d events=%zu presets=%zu\n",(unsigned long long)samples,max,energy,tails,p.events.size(),p.presets.size());
 bool cross=true;std::thread t([&]{Block b;cross=candidate.render(b);});t.join();check(!cross,"owner thread rejects");
 check(!candidate.seek(50)&&candidate.seek(0)&&candidate.position()==0&&candidate.generation()==2,"explicit restart only");
 check(candidate.render(x)&&x==first,"restart state exact");
 check(candidate.stop()&&candidate.logicalHeldCount()==0&&candidate.render(x),"stop mid-project releases");auto count=candidate.eventCount();check(candidate.stop()&&candidate.eventCount()==count,"idempotent STOP");
 candidate.close();check(!candidate.render(x),"close rejects");
 Adapter<FaultHost> fault(*a,p,2,1);check(fault.start(),"fault host opens");x.fill(.3f);check(!fault.render(x)&&fault.state()==Transport::Fault&&x[0]==.3f&&!fault.render(x)&&fault.close(),"fault no partial publish and closed");
 puts("PASS fault containment and idempotent STOP");
 puts("PASS transport owner, restart, STOP and close; output only memory");
 // Wasmi diagnostic on a small project, no AOT execution.
 auto wa=Admission::load(argv[1],"",true);check(bool(wa),"Wasmi pin");
 Project small;small.tracks=2;small.blocks=20;small.events={{0,{144,60,90,0}},{5,{128,60,0,0}}};small.validate();
 Adapter<MultiRack> wm(*wa,small,2,1);check(wm.start()&&wm.render(x),"Wasmi adapter");check(wm.stop()&&wm.render(x),"Wasmi release");
 puts("PASS Wasmi portable adapter");
 // Only the new qualification route: exact 0.5.0 Rack scheduler, 8/2 stress.
 Rack s8;ReferenceRack050 r8;MultiRack c8;check(s8.open(a->raw(),a->aot(),8)&&r8.open(a->raw(),a->aot(),8,2,true,1)&&c8.open(a->raw(),a->aot(),8,2,true,1),"8/2 open");
 for(int t=0;t<8;t++)for(int k=0;k<16;k++){Event e{144,60+k-t,94.f,t};check(s8.event(e)&&r8.event(e)&&c8.event(e),"8/2 note");}
 double stressEnergy=0,stressDiff=0;
 for(int k=0;k<128;k++){if(k==40){Event e{0,10,1100};check(s8.event(e)&&r8.event(e)&&c8.event(e),"8/2 automation");}if(k==80)for(int t=0;t<8;t++)for(int i=0;i<16;i++){Event e{128,60+i-t,0.f,t};check(s8.event(e)&&r8.event(e)&&c8.event(e),"8/2 release");}check(s8.mix(x)&&r8.mix(y)&&c8.mix(z),"8/2 mix");for(int i=0;i<Samples;i++){stressEnergy+=double(x[i])*x[i];stressDiff=std::max({stressDiff,std::abs(double(x[i])-y[i]),std::abs(double(x[i])-z[i])});}}
 check(stressDiff==0&&stressEnergy>0,"8/2 exact");
 printf("PASS 8/2 stress 0.5 source scheduler A/B samples=%d max_abs=%.12g energy=%.9g\n",128*Samples,stressDiff,stressEnergy);
}
