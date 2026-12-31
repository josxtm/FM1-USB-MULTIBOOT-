#pragma once
#include "../engine/multicore.hpp"
#include "abi1-bounds.hpp"
#include <openssl/sha.h>
#include <cstdio>
#include <fstream>
#include <sstream>
#include <iomanip>
#include <locale>
#include <thread>
#include <stdexcept>
#include <type_traits>
#include <set>
namespace flow07 {
using namespace lab;
inline constexpr const char* FMX_PIN="b3be5876d7417a52ddba7a2691b94f1a7a0922fde2f205e704c1c975433671bb";
inline constexpr const char* AOT_ARM_PIN="4134df0ffa347221c7d731f4956f21b0ea599791d8945b4889e4388e69e8505c";
inline constexpr const char* AOT_HOST_PIN="089f58a57273812df1bbe3b63eb47d62394e96004a3d397712ecb8118d25bfaf";
inline void require(bool b,const char* why){if(!b)throw std::runtime_error(why);}
inline std::string hexSHA(const Bytes& data){unsigned char d[32];SHA256(data.data(),data.size(),d);char h[65];for(int i=0;i<32;i++)std::snprintf(h+2*i,3,"%02x",d[i]);return h;}
inline Bytes boundedRead(const std::string& path,size_t limit){std::ifstream f(path,std::ios::binary|std::ios::ate);require(bool(f),"open");auto n=f.tellg();require(n>=0&&(uint64_t)n<=limit,"size");f.seekg(0);Bytes data(static_cast<size_t>(n));require(bool(f.read(reinterpret_cast<char*>(data.data()),n)),"read");return data;}
class Admission {
 Bytes raw_,aot_;Admission(Bytes raw,Bytes aot):raw_(std::move(raw)),aot_(std::move(aot)){}
 public:
 Admission(const Admission&)=delete;Admission& operator=(const Admission&)=delete;
 static std::unique_ptr<Admission> load(const std::string& fmx,const std::string& aot,bool wasmi){
  auto raw=boundedRead(fmx,4194304);require(raw.size()==629783&&hexSHA(raw)==FMX_PIN,"FMX pin");Bytes code;
  if(!wasmi){
   code=boundedRead(aot,1048576);
   // Host harness is x86_64; Android integration must use its authorized
   // ARM64 digest and a device-local verifier. Never load arbitrary AOT.
#if defined(__aarch64__)
   require(code.size()==64276&&hexSHA(code)==AOT_ARM_PIN,"AOT ARM64 pin");
#elif defined(__x86_64__)
   require(code.size()==74264&&hexSHA(code)==AOT_HOST_PIN,"AOT host pin");
#else
   throw std::runtime_error("unsupported architecture");
#endif
  }else require(aot.empty(),"Wasmi no AOT");
  return std::unique_ptr<Admission>(new Admission(std::move(raw),std::move(code)));
 }
 const Bytes& raw()const{return raw_;}const Bytes& aot()const{return aot_;}
};
struct PresetOverride{int track,param;float value;};
struct TimedEvent{uint64_t block;Event event;};
inline bool paramOK(int n,float v){return n>=0&&n<30&&std::isfinite(v)&&v>=Bounds[n].lo&&v<=Bounds[n].hi&&(!Bounds[n].step||std::floor(v)==v);}
struct Project{
 int tracks=0;uint64_t blocks=0;std::vector<PresetOverride> presets;std::vector<TimedEvent> events;
 void validate()const{
  require(tracks>=1&&tracks<=Tracks&&blocks>=1&&blocks<=1000000,"lab tracks or duration");
  require(presets.size()<=size_t(tracks)*30&&events.size()<=100000,"project limits");
  std::set<std::pair<int,int>> keys;
  for(auto p:presets)require(p.track>=0&&p.track<tracks&&paramOK(p.param,p.value)&&keys.emplace(p.track,p.param).second,"preset override");
  std::array<std::bitset<128>,Tracks> held{};uint64_t prev=0;size_t inBlock=presets.size(),gates=0;
  for(auto e:events){
   auto v=e.event;require(e.block<blocks&&e.block>=prev&&v.track>=0&&v.track<tracks,"event route/order");
   if(e.block!=prev){inBlock=0;prev=e.block;}require(++inBlock<=1024,"atomic block admission");
   if(v.type==0)require(paramOK(v.key,v.value),"parameter range");
   else{
    require((v.type==144||v.type==128)&&v.key>=0&&v.key<=127&&std::isfinite(v.value)&&std::floor(v.value)==v.value,"note type");
    if(v.type==144){require(v.value>=1&&v.value<=127&&!held[v.track].test(v.key),"explicit release before retrigger");held[v.track].set(v.key);require(++gates<=1024,"lab release queue");}
    else{require(v.value==0&&held[v.track].test(v.key),"unknown note-off");held[v.track].reset(v.key);--gates;}
   }
  }
 }
 std::string serialize()const{
  validate();std::ostringstream o;o.imbue(std::locale::classic());o<<std::setprecision(9)<<"FLOW-PROJECT 1\nFMX "<<FMX_PIN<<"\nAOT_ARM64 "<<AOT_ARM_PIN<<"\nAOT_X86_64 "<<AOT_HOST_PIN<<"\nCLOCK 48000 256\nTRACKS "<<tracks<<"\nBLOCKS "<<blocks<<"\nPRESETS "<<presets.size()<<"\n";
  for(auto p:presets)o<<"P "<<p.track<<" "<<p.param<<" "<<p.value<<"\n";
  o<<"EVENTS "<<events.size()<<"\n";for(auto e:events)o<<"E "<<e.block<<" "<<e.event.track<<" "<<e.event.type<<" "<<e.event.key<<" "<<e.event.value<<"\n";
  o<<"END\n";return o.str();
 }
 static Project parse(const std::string& text){
  require(text.size()<=8388608,"project bytes");std::istringstream in(text);in.imbue(std::locale::classic());
  auto word=[&](const char* w){std::string token;require(bool(in>>token)&&token==w,"project grammar");};
  word("FLOW-PROJECT");word("1");word("FMX");word(FMX_PIN);word("AOT_ARM64");word(AOT_ARM_PIN);word("AOT_X86_64");word(AOT_HOST_PIN);word("CLOCK");word("48000");word("256");
  Project p;word("TRACKS");require(bool(in>>p.tracks),"tracks");word("BLOCKS");require(bool(in>>p.blocks),"duration");word("PRESETS");size_t n;require(bool(in>>n)&&n<=960,"preset count");
  for(size_t i=0;i<n;i++){word("P");PresetOverride v;require(bool(in>>v.track>>v.param>>v.value),"preset");p.presets.push_back(v);}
  word("EVENTS");require(bool(in>>n)&&n<=100000,"event count");
  for(size_t i=0;i<n;i++){word("E");TimedEvent e;require(bool(in>>e.block>>e.event.track>>e.event.type>>e.event.key>>e.event.value),"event");p.events.push_back(e);}
  word("END");std::string extra;require(!(in>>extra),"trailing content");p.validate();return p;
 }
 static Project read(const std::string& path){auto data=boundedRead(path,8388608);return parse(std::string(data.begin(),data.end()));}
};
enum class Transport{Loaded,Playing,Releasing,Fault,Closed};
// Single owner: create/render/stop/restart/close on that thread; only
// block-boundary scheduling; no output I/O, audio device or sample files.
template<class Host> class Adapter {
 const Admission& input_;const Project project_;const int workers_,profile_;
 const std::thread::id owner_=std::this_thread::get_id();
 std::unique_ptr<Host> host_;
 std::array<std::bitset<128>,Tracks> held_{};
 Transport state_=Transport::Loaded;uint64_t pos_=0,generation_=0,events_=0;size_t cursor_=0;
 bool owner()const{return std::this_thread::get_id()==owner_;}
 bool fail(){state_=Transport::Fault;return false;}
 bool emit(Event e){if(!host_->event(e))return fail();++events_;if(e.type==144)held_[e.track].set(e.key);if(e.type==128)held_[e.track].reset(e.key);return true;}
 public:
 Adapter(const Admission& input,const Project& project,int workers,int profile):input_(input),project_(project),workers_(workers),profile_(profile){project_.validate();require(workers>=1&&workers<=8&&profile>=0&&profile<=2,"host selection");}
 Adapter(const Adapter&)=delete;Adapter& operator=(const Adapter&)=delete;
 bool start(){
  if(!owner()||state_!=Transport::Loaded)return false;
  try{host_=std::make_unique<Host>();bool ok;
   if constexpr(std::is_same_v<Host,Rack>)ok=host_->open(input_.raw(),input_.aot(),project_.tracks);
   else ok=host_->open(input_.raw(),input_.aot(),project_.tracks,workers_,true,profile_);
   if(!ok)return fail();pos_=cursor_=events_=0;for(auto& x:held_)x.reset();++generation_;state_=Transport::Playing;
   for(auto p:project_.presets)if(!emit({0,p.param,p.value,p.track}))return false;
   return true;
  }catch(...){return fail();}
 }
 bool render(Block& out){
  if(!owner()||!host_||(state_!=Transport::Playing&&state_!=Transport::Releasing))return false;
  if(state_==Transport::Playing&&pos_==project_.blocks)if(!stop())return false;
  if(state_==Transport::Playing)while(cursor_<project_.events.size()&&project_.events[cursor_].block==pos_){if(!emit(project_.events[cursor_++].event))return false;}
  Block candidate;if(!host_->mix(candidate))return fail();out=candidate;if(state_==Transport::Playing)++pos_;return true;
 }
 bool stop(){
  if(!owner()||!host_)return false;if(state_==Transport::Releasing)return true;if(state_!=Transport::Playing)return false;
  for(int t=0;t<project_.tracks;t++)for(int k=0;k<128;k++)if(held_[t].test(k))if(!emit({128,k,0.f,t}))return false;
  state_=Transport::Releasing;return true;
 }
 bool seek(uint64_t position){
  if(!owner()||position!=0||state_==Transport::Closed)return false;
  host_.reset();state_=Transport::Loaded;return start();
 }
 bool close(){if(!owner())return false;host_.reset();state_=Transport::Closed;return true;}
 uint64_t position()const{return pos_;}uint64_t generation()const{return generation_;}uint64_t eventCount()const{return events_;}Transport state()const{return state_;}size_t logicalHeldCount()const{size_t count=0;for(int t=0;t<project_.tracks;t++)count+=held_[t].count();return count;}
};
}
