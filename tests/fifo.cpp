#include "../engine/fifo.hpp"

#include <cassert>
#include <iostream>
#include <thread>
using namespace lab;
int main() {
  AudioFifo f;
  float x[2048];
  for (int i = 0; i < 4; i++) {
    auto b = f.reserve();
    assert(b);
    b->fill(i + 1);
    f.commit();
  }
  assert(!f.reserve());
  for (int n : {192, 512, 113, 256}) {
    static int offset = 0;
    f.consume(x, n);
    for (int i = 0; i < 2 * n; i++, offset++)
      assert(x[i] == (offset < 2048 ? 1 + offset / 512 : 0));
  }
  assert(f.gaps == 1 && f.missing == 49 && f.peek() == nullptr);
  Ring<Event, 512> q;
  std::thread producer([&] {
    for (int i = 0; i < 500000; i++) {
      Event *p;
      while (!(p = q.reserve())) std::this_thread::yield();
      *p = {144, i, 100};
      q.commit();
    }
  });
  for (int i = 0; i < 500000; i++) {
    const Event *p;
    while (!(p = q.peek())) std::this_thread::yield();
    assert(p->key == i);
    q.pop();
  }
  producer.join();
  std::cout << "PASS 500000 SPSC events, overflow refusal, partial blocks, 49 "
               "zero-filled frames\n";
}
