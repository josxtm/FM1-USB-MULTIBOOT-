#pragma once
#include <array>
#include <atomic>
#include <algorithm>
#include <cstdint>
#include <cstring>
#include <memory>
#include <vector>
#include <chrono>
#include <limits>
namespace lab {
using TraceClock=std::chrono::steady_clock;
constexpr uint32_t NA6=0xffffffffu, TraceStride=64, TracePre=32, TracePost=64, TraceCapacity=16384;
constexpr int ProducerFields=48, CallbackFields=15;
static_assert(std::atomic<uint64_t>::is_always_lock_free&&std::atomic<uint32_t>::is_always_lock_free,"realtime trace counters must be lock-free");
inline uint32_t us6(long long ns){return ns<0?NA6:uint32_t(std::min<long long>(NA6-1,ns/1000));}
inline long long ns6(TraceClock::time_point a,TraceClock::time_point b){return std::chrono::duration_cast<std::chrono::nanoseconds>(b-a).count();}
inline uint32_t stamp6(TraceClock::time_point origin,TraceClock::time_point t){return us6(ns6(origin,t));}
// Independent producer and consumer writers. No reader until close. Stores
// periodic samples + complete bounded pre/post gap windows without allocation.
template<size_t Fields> class TraceWriter{
 using Rec=std::array<uint32_t,Fields>;
 struct Slot{Rec rec{};bool saved=false;};
 std::array<Slot,TracePre+1> recent{};
 std::unique_ptr<Rec[]> archive;
 uint32_t cap=0,used=0,seen=0,lost=0,lastEpoch=0,post=0;
 void save(Slot& s){if(s.saved)return;s.saved=true;if(used<cap)archive[used++]=s.rec;else ++lost;}
 public:
 void init(uint32_t capacity=TraceCapacity){archive=std::make_unique<Rec[]>(capacity);cap=capacity;used=seen=lost=lastEpoch=post=0;}
 bool enabled()const{return bool(archive);}
 void record(const Rec& r,uint32_t epoch){
  if(!archive)return;
  if(epoch!=lastEpoch){
   uint32_t first=seen>TracePre?seen-TracePre:0;
   for(uint32_t i=first;i<seen;i++)save(recent[i%recent.size()]);
   post=TracePost;lastEpoch=epoch;
  }
  auto& slot=recent[seen%recent.size()];slot.rec=r;slot.saved=false;
  if(seen%TraceStride==0||post>0)save(slot);
  if(post) --post;
  ++seen;
 }
 uint32_t stored()const{return used;}uint32_t total()const{return seen;}uint32_t dropped()const{return lost;}
 // Header: magic, version, kind, fields, records, seen, dropped, stride, pre, post.
 // Explicit little-endian uint32; timestamps µs relative to session origin; N/D 0xffffffff.
 std::vector<uint8_t> bytes(uint32_t kind)const{
  if(!archive)return {};
  std::vector<uint8_t> out;out.reserve((10+size_t(used)*Fields)*4);
  auto put=[&](uint32_t x){for(int i=0;i<4;i++)out.push_back(uint8_t(x>>(8*i)));};
  for(uint32_t x:{uint32_t(0x36434c46),1u,kind,uint32_t(Fields),used,seen,lost,TraceStride,TracePre,TracePost})put(x);
  for(uint32_t i=0;i<used;i++)for(auto x:archive[i])put(x);
  return out;
 }
};
}
