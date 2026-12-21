#include <charconv>
#include <iomanip>
#include <sstream>
#include <stdexcept>
#include <tcfp/model.hpp>
namespace tcfp {
Q sine(unsigned p) {
  constexpr Q t[] = {0, 25080, 46341, 60548, 65536, 60548, 46341, 25080};
  return t[(p >> 4) & 7] * (p & 128 ? -1 : 1);
}
Q hyper(Q x) {
  constexpr Q t[] = {2047,  6126,  10157, 14112, 17961, 21681, 25250, 28652,
                     31873, 34904, 37740, 40379, 42823, 45075, 47142, 49031,
                     50752, 52314, 53727, 55003, 56152, 57185, 58110, 58939,
                     59680, 60340, 60929, 61454, 61920, 62335, 62703, 63029,
                     63319, 63576, 63803, 64004, 64182, 64340, 64479, 64603,
                     64712, 64808, 64893, 64968, 65035, 65093, 65145, 65191,
                     65231, 65267, 65299, 65327, 65351, 65373, 65392, 65409,
                     65424, 65437, 65449, 65459, 65468, 65476, 65483, 65489};
  auto a = mag(x);
  return !x ? 0 : (x < 0 ? -1 : 1) * (a >= 4 * U ? 65536 : t[a / 4096]);
}
void Config::validate() const {
  auto fits = [](int x, int hi) { return x >= 0 && x <= hi; };
  if (!fits(tag, 255) || !fits(op, 7) || !fits(it, 255) || !fits(phase, 255) ||
      !fits(limit, 65535) || !fits(a, 3) || !fits(b, 3) || !fits(dst, 3) ||
      !fits(en, 1) || !fits(micro, 1) || !fits(nonlinear, 7))
    throw std::invalid_argument("configuration range");
}
void Config::decode(std::uint32_t w) {
  op = w & 7;
  micro = (w >> 3) & 1;
  a = (w >> 4) & 3;
  b = (w >> 6) & 3;
  dst = (w >> 8) & 3;
  it = (w >> 10) & 255;
  en = (w >> 18) & 1;
  amp = ((w >> 19) & 15) * 2048;
  phase = (w >> 23) & 255;
  floor = w >> 31 ? 32768 : 16384;
}
Local iteration(Tile x, const Config &c, unsigned phase) {
  Q a = x.at(c.a), b = x.at(c.b);
  auto absA = sat(mag(a));
  if (c.tag & 8) {
    for (auto [bit, shift] : {std::pair{30, 3}, {28, 2}, {26, 1}})
      if ((absA >> bit) & 1) {
        a >>= shift;
        break;
      }
  }
  int cost = 8;
  Q y = a;
  switch (c.op) {
  case 0:
    y = sat(Wide(a) + b);
    break;
  case 1:
    y = sat(Wide(a) - b);
    break;
  case 2:
    y = mul(a, b);
    ++cost;
    break;
  case 4: {
    Wide den = mag(b);
    switch (c.tag >> 6) {
    case 1:
      den = std::max<Wide>(16384, den);
      break;
    case 2: {
      Wide bucket = 16384;
      for (int t : {24576, 49152, 98304, 196608})
        if (den >= t)
          bucket *= 2;
      den = bucket;
      break;
    }
    case 3: {
      Q lo = sat(mag(c.floor));
      if (lo < 8192)
        lo = 16384;
      if (c.en) {
        Q f = std::max<Q>(8192, sat(U + mul(c.amp, sine(phase))));
        if ((c.tag & 16) && absA >= 1073741824)
          f = sat(Wide(f) * 2);
        den = narrow(sat(den), f);
      }
      den = std::max<Wide>(lo, den);
      break;
    }
    }
    y = divide(a, wrap(b < 0 ? -den : den));
    cost = den ? 60 : 11;
    break;
  }
  default:
    if (c.op < 0 || c.op > 7)
      throw std::invalid_argument("opcode");
  }
  if ((c.tag & 4) && (y >= 1073741824 || y < -1073741824))
    y >>= 1;
  auto dst = c.micro ? c.dst : 0;
  Q old = x.at(dst);
  if (c.micro)
    x[dst] = y;
  else {
    if (!((c.nonlinear & 4) && !c.tag && !c.en && c.op==2 && c.it==1 && !c.a && c.b==1 && !c.dst))
      x[1] = old;
    x[0] = sat(Wide(sat(Wide(y) + x[2])) + x[3]);
  }
  return {x, mag(Wide(x[dst]) - old) < c.eps, cost};
}
Local local(Tile x, const Config &c) {
  c.validate();
  Local out{};
  int clocks = 0;
  for (int i = 0; i < std::max(c.it, 1); ++i) {
    out = iteration(x, c, i * c.phase);
    clocks += out.clocks;
    x = out.x;
  }
  out.clocks = clocks;
  return out;
}
Q couple(Tile p, const Tile &w, bool nonlinear, bool full) {
  Q sum = 0;
  for (int i = 0; i < 4; ++i)
    sum = sat(Wide(sum) +
              (nonlinear ? mul(hyper(p[i]), w[i]) : full ? mul(p[i], w[i]) : narrow(p[i], w[i])));
  return sum;
}
Tile injected(const Grid &g, int n, int i, const Config &c) {
  auto x = g.at(i);
  if (!c.micro || c.weights != Tile{}) {
    int r = i / n, k = i % n;
    auto tap = [&](int a, int b) {
      return g.at(((r + n + a) % n) * n + (k + n + b) % n)[0];
    };
    x[2] = couple({tap(-1, 0), tap(1, 0), tap(0, 1), tap(0, -1)}, c.weights,
                  c.nonlinear & 1, c.nonlinear & 2);
  }
  return x;
}
static int size(int n) {
  if (n < 1 || n > 7)
    throw std::invalid_argument("grid side");
  return n * n;
}
Step step(const Grid &g, int n, const Config &c) {
  if (int(g.size()) != size(n))
    throw std::invalid_argument("shape");
  Step next{g, true, 0};
  for (int i = 0; i < n * n; ++i) {
    auto y = local(injected(g, n, i, c), c);
    next.x[i] = y.x;
    next.cv &= y.cv;
    next.clocks = std::max(next.clocks, y.clocks);
  }
  next.clocks += 11;
  return next;
}
Outcome run(Grid x, int n, const Config &c) {
  Mask t = 0;
  for (int k = 1;; k++) {
    auto s = step(x, n, c);
    t += s.clocks;
    x = std::move(s.x);
    if (s.cv || k >= c.limit)
      return {std::move(x), s.cv, k, t};
  }
}
Machine::Machine(int n) : side(n), x(size(n)), cores(size(n)) {}
Tile Machine::read(int r, int k) const {
  return r >= 0 && k >= 0 && r < side && k < side ? x[r * side + k] : Tile{};
}
bool Machine::load(int r, int k, Tile data) {
  if (busy() || r < 0 || k < 0 || r >= side || k >= side)
    return false;
  x[r * side + k] = data;
  return true;
}
int Machine::status() const {
  return busy() * 128 + done() * 64 + cv * 32 + (fsm == 1 && age == 0) * 16 +
         (fsm == 2 && age == 8) * 8 + fsm;
}
void Machine::tick(bool reset, const Config *start) {
  if (reset) {
    *this = Machine(side);
    return;
  }
  Mask commit = pulses;
  accepted = div_start = div_done = false;
  pulses = 0;
  if (fsm != 2)
    completed = 0;
  if (fsm == 4) {
    fsm = 0;
    return;
  }
  if (!fsm) {
    if (start) {
      start->validate();
      cfg = *start;
      fsm = 1;
      age = count = 0;
      cv = false;
      accepted = true;
    }
    return;
  }
  ++age;
  if (fsm == 1) {
    if (age == 1)
      snapshot = x;
    if (age == 8)
      fsm = 2;
    return;
  }
  if (fsm == 3) {
    if (unanimous || count >= cfg.limit) {
      cv = unanimous;
      fsm = 4;
    } else {
      age = 0;
      fsm = 1;
    }
    return;
  }
  if (age == 9)
    unanimous = true;
  for (int i = 0; i < side * side; i++) {
    Mask bit = Mask(1) << i;
    auto &a = cores[i];
    if (commit & bit) {
      x[i] = a.result.x;
      unanimous &= a.result.cv;
      completed |= bit;
    }
    if (completed & bit)
      continue;
    if (age == 9) {
      a = {};
      a.result = iteration(injected(snapshot, side, i, cfg), cfg, 0);
      continue;
    }
    ++a.elapsed;
    if (!i && cfg.op == 4) {
      div_start = a.elapsed == 7;
      div_done = a.elapsed == a.result.clocks - 3;
    }
    if (a.elapsed == a.result.clocks) {
      if (++a.iter >= std::max(cfg.it, 1))
        pulses |= bit;
      else {
        a.phase = (a.phase + cfg.phase) & 255;
        a.elapsed = 0;
        a.result = iteration(a.result.x, cfg, a.phase);
      }
    }
  }
  if (completed == (Mask(1) << x.size()) - 1) {
    ++count;
    fsm = 3;
  }
}
Q hexq(std::string s) {
  std::uint32_t x;
  auto end = s.data() + s.size();
  auto r = std::from_chars(s.data(), end, x, 16);
  if (r.ec != std::errc{} || r.ptr != end)
    throw std::invalid_argument("raw hex " + s);
  return wrap(x);
}
Tile unpack(std::string s) {
  if (s.empty() || s.size() > 32)
    throw std::invalid_argument("tile encoding");
  s.insert(0, 32 - s.size(), '0');
  Tile x;
  for (int j = 0; j < 4; j++)
    x[j] = hexq(s.substr(24 - 8 * j, 8));
  return x;
}
std::string pack(Tile x) {
  std::ostringstream out;
  out << std::hex << std::setfill('0');
  for (int j = 3; j >= 0; j--)
    out << std::setw(8) << std::uint32_t(x[j]);
  return out.str();
}
Config config(std::istream &in) {
  Config c;
  auto get = [&]() {
    std::string s;
    in >> s;
    return hexq(s);
  };
  c.tag = get();
  c.op = get();
  c.it = get();
  c.micro = get();
  c.a = get();
  c.b = get();
  c.dst = get();
  c.en = get();
  c.amp = get();
  c.phase = get();
  c.floor = get();
  c.eps = get();
  c.nonlinear = get();
  for (auto &v : c.weights)
    v = get();
  c.limit = get();
  c.validate();
  return c;
}
Grid input(std::istream &in, int n) {
  Grid x(size(n));
  for (auto &t : x) {
    std::string s;
    in >> s;
    t = unpack(s);
  }
  return x;
}
} // namespace tcfp
