#pragma once
#include "rack.hpp"
namespace lab {
// Original deterministic diagnostic score, 128 BPM, two-bar 32-step loop.
// All instances of the SAME FMX. Roles are pitched test patterns, not separate
// drum samples or instrument engines. Quantize events to first block boundary
// at/after exact 5625-frame sixteenth. No protected melodies or recordings.
struct Score6 {
 const int tracks;long long lastStep=-1;
 std::array<std::array<int,4>,Tracks> notes{};
 std::array<int,Tracks> held{};
 std::array<long long,Tracks> due{};
 uint64_t noteOn=0,noteOff=0,automation=0,events=0;
 explicit Score6(int n):tracks(n){}
 template<class Emit> bool tick(uint64_t block,Emit emit){
  const long long step=block*uint64_t(Frames)/5625;
  if(step==lastStep)return true;
  if(step!=lastStep+1)return false;
  lastStep=step;int s=int(step%32);
  auto send=[&](Event e){if(!emit(e))return false;++events;if(e.type==144)++noteOn;else if(e.type==128)++noteOff;else ++automation;return true;};
  for(int t=0;t<tracks;t++){
   int role=t%4,group=t/4,trans=(group%3)*2;
   bool attack=false;int length=1,num=1;std::array<int,4> pitches{};int vel=80;
   switch(role){
    case 0:attack=s%4==0||((s%8==6)&&(group%2==0));pitches[0]=36+group%5;vel=s%4==0?105:67;break;
    case 1:attack=(s%8==0||s%8==3||s%8==6);pitches[0]=43+trans+((s/8)%2?3:0)+(s%8==6?5:0);length=s%8==0?2:1;vel=90;break;
    case 2:attack=s%8==0||(s%8==4&&group%2==0);pitches={55+trans,58+trans,62+trans,65+trans};num=s>=16?4:3;length=3;vel=74;break;
    case 3:attack=(s%4!=3)&&(s<16||s%2==0);pitches[0]=67+trans+std::array<int,4>{0,5,3,8}[s%4];vel=65+(s%4)*7;break;
   }
   if(s==31)attack=false; // deliberate release space before loop
   if(held[t]&&(step>=due[t]||attack)){for(int i=0;i<held[t];i++)if(!send({128,notes[t][i],0.f,t}))return false;held[t]=0;}
   if(s%8==0&&role==2)if(!send({0,10,float(1100+(s/8)*800),t}))return false;
   if(attack){for(int i=0;i<num;i++){if(!send({144,pitches[i],float(vel),t}))return false;notes[t][i]=pitches[i];}held[t]=num;due[t]=step+length;}
  }
  return true;
 }
};
}
