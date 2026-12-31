#pragma once
#include <algorithm>
#include <cstdint>
namespace lab {
// Limit only the final audible callback (not DSP or FIFO). Wall deadline
// deliberately 14.5 seconds and programme cap 14 seconds, margin for stop.
inline int auditionAllowed(uint64_t cap,uint64_t used,long long elapsedNs,int frames){
 if(frames<=0||elapsedNs>=14500000000LL||used>=cap)return 0;
 return int(std::min<uint64_t>(cap-used,uint64_t(frames)));
}
}
