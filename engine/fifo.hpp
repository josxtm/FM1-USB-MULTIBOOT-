#pragma once
#include <atomic>

#include "rack.hpp"

namespace lab {
// One writer and one reader. A published slot is immutable until consumed.
template <class T, unsigned N>
class Ring {
  static_assert((N & (N - 1)) == 0 &&
                std::atomic<unsigned>::is_always_lock_free);
  std::array<T, N> slots{};
  alignas(64) std::atomic<unsigned> write{0};
  alignas(64) std::atomic<unsigned> read{0};

 public:
  T* reserve() {
    auto w = write.load(std::memory_order_relaxed);
    return w - read.load(std::memory_order_acquire) == N ? nullptr
                                                         : &slots[w & (N - 1)];
  }
  void commit() { write.fetch_add(1, std::memory_order_release); }
  const T* peek() {
    auto r = read.load(std::memory_order_relaxed);
    return r == write.load(std::memory_order_acquire) ? nullptr
                                                      : &slots[r & (N - 1)];
  }
  unsigned size() const {auto r=read.load(std::memory_order_acquire);auto w=write.load(std::memory_order_acquire);return std::min(N,w-r);}
  void pop() { read.fetch_add(1, std::memory_order_release); }
};

struct AudioFifo : Ring<Block, 4> {
  int offset = 0;
  std::atomic<unsigned> missing{0}, gaps{0};
  std::atomic<uint64_t> callbackFrames{0};
  void output(float* dst,int frames,bool silent){consume(dst,frames);callbackFrames.fetch_add(frames,std::memory_order_relaxed);if(silent)std::fill_n(dst,2*frames,0.f);}
  void consume(float* dst, int frames) {
    while (frames > 0) {
      const Block* p = peek();
      if (!p) {
        std::fill_n(dst, 2 * frames, 0.f);
        missing.fetch_add(frames, std::memory_order_relaxed);
        gaps.fetch_add(1, std::memory_order_relaxed);
        break;
      }
      int n = std::min(frames, Frames - offset);
      std::copy_n(p->data() + 2 * offset, 2 * n, dst);
      dst += 2 * n;
      frames -= n;
      offset += n;
      if (offset == Frames) {
        offset = 0;
        pop();
      }
    }
  }
};
}  // namespace lab
