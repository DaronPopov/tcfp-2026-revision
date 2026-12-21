#include <iostream>
#include <stdexcept>
#include <tcfp/profiles.hpp>
using namespace tcfp;
#define EXPECT(x)                                                              \
  if (!(x))                                                                    \
  throw std::runtime_error(#x)
int main() {
  Config c{192, 4, 1, 1, 0, 1, 0, 1, 0, 0, 16384, 0};
  auto y = local(unpack("0002000000010000"), c);
  EXPECT(y.x == unpack("2000000008000") && y.clocks == 60 && !y.cv);
  Machine m(2);
  c = {};
  c.micro = 1;
  c.op = 3;
  c.a = 2;
  c.b = 1;
  EXPECT(!m.load(0, 2, {17, 0, 0, 0}) && m.read(1, 0) == Tile{});
  for (int n = 0; n < 20; n++) {
    m.tick(true);
    c.limit = n % 2;
    m.tick(false, &c);
    for (int t = 0; t < n; t++)
      m.tick();
    if (n < 18)
      m.tick(false, &c);
    m.tick(true);
    EXPECT(!m.busy() && !m.done() && !m.count);
  }
  for (int n : {0, 1}) {
    c.limit = n;
    m.tick(false, &c);
    for (int i = 0; i < 19; i++) {
      m.tick(false, i < 10 ? &c : nullptr);
      EXPECT(!m.accepted);
    }
    EXPECT(m.done() && m.count == 1);
    m.tick(false, &c);
    EXPECT(!m.busy() && !m.accepted);
  }
  c.op = 4;
  m.load(0, 0, unpack("1000000000000"));
  m.tick(false, &c);
  for (int i = 0; i < 100; i++) {
    m.tick();
    EXPECT(m.done() == (i == 70));
  }
  EXPECT(m.count == 1 && !m.busy());
  for (int n = 0; n < 6; n++) {
    Host h;
    Bytes b = {87, 3, 0, 0, 0, 1};
    b.resize(n);
    try {
      h.packet(b);
      return 1;
    } catch (const std::invalid_argument &) {
    }
    h.frameError(false);
    EXPECT(h.read(3) == 100);
  }
  alternate::Pool pool;
  EXPECT(pool.request(1, 0, 0, 0, 0).grant);
  auto r = pool.request(1, 0, 1, 0, 0);
  EXPECT(!r.grant && r.fail && !r.error && r.free == 16);
  EXPECT(pool.request(1, 4, 0, 0, 0).grant);
  pool = {};
  EXPECT(pool.request(1, 1, 0, 0, 0).grant);
  EXPECT(pool.request(0, 0, 1, 0, 0).error);
  EXPECT(pool.request(0, 0, 1, 1, 1).error);
  EXPECT(pool.request(1, 5, 0, 0, 0).fail);
  EXPECT(pool.request(0, 0, 1, 0, 1).free == 16);
  EXPECT(pool.request(0, 0, 1, 0, 1).error);
  for (unsigned phase = 0; phase < 256; phase++)
    EXPECT(sine(phase) == -sine(phase + 128));
  for (int i = 1; i <= 4 * 65536 + 1; i++) {
    EXPECT(hyper(i) == -hyper(-i));
    EXPECT(hyper(i) >= hyper(i - 1));
  }
  std::cout << "cold DIV, alias, resets, limits, start, mixed, partial writes, "
               "allocator errors and exhaustive LUT properties matched\n";
}
