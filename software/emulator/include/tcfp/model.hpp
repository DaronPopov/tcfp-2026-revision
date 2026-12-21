#pragma once
#include <algorithm>
#include <array>
#include <cstdint>
#include <iosfwd>
#include <string>
#include <vector>
namespace tcfp {
using Q = std::int32_t;
using Wide = std::int64_t;
using Mask = std::uint64_t;
using Tile = std::array<Q, 4>;
using Grid = std::vector<Tile>;
constexpr Wide U = 65536, L = -2147483648LL, H = 2147483647;
constexpr Q wrap(Wide x) {
  auto u = std::uint32_t(x);
  return Q(u > H ? Wide(u) - 4294967296LL : Wide(u));
}
constexpr Q sat(Wide x) { return Q(std::clamp(x, L, H)); }
constexpr Wide mag(Wide x) { return x < 0 ? -x : x; }
constexpr Q mul(Q a, Q b) { return sat((Wide(a) * b) >> 16); }
constexpr Q narrow(Q a, Q b) { return sat(Wide(a >> 12) * (b >> 12) * 256); }
constexpr Q divide(Q a, Q b) {
  return b ? sat(Wide(a) * U / b) : Q(a < 0 ? L : H);
}
Q sine(unsigned);
Q hyper(Q);
struct Config {
  int tag = 0, op = 0, it = 1, micro = 0, a = 0, b = 0, dst = 0, en = 0;
  Q amp = 0;
  int phase = 0;
  Q floor = 16384, eps = 0;
  int nonlinear = 0;
  Tile weights{};
  int limit = 1;
  void validate() const;
  void decode(std::uint32_t word);
};
struct Local {
  Tile x;
  bool cv;
  int clocks;
};
Local iteration(Tile, const Config &, unsigned phase);
Local local(Tile, const Config &);
Q couple(Tile, const Tile &, bool, bool = false);
Tile injected(const Grid &, int, int, const Config &);
struct Step {
  Grid x;
  bool cv;
  int clocks;
};
Step step(const Grid &, int, const Config &);
struct Outcome {
  Grid x;
  bool cv;
  int count;
  Mask clocks;
};
Outcome run(Grid, int, const Config &);
struct Machine {
  explicit Machine(int side = 7);
  int side;
  Grid x;
  Config cfg;
  int fsm = 0, age = 0, count = 0;
  bool cv = false;
  Mask pulses = 0, completed = 0;
  bool div_start = false, div_done = false, accepted = false;
  bool busy() const { return fsm >= 1 && fsm <= 3; }
  bool done() const { return fsm == 4; }
  int status() const;
  void tick(bool rst = false, const Config *launch = nullptr);
  Tile read(int, int) const;
  bool load(int, int, Tile);

private:
  struct Core {
    Local result{};
    int elapsed = 0, iter = 0;
    unsigned phase = 0;
  };
  Grid snapshot;
  std::vector<Core> cores;
  bool unanimous = false;
};
Tile unpack(std::string);
std::string pack(Tile);
Q hexq(std::string);
Config config(std::istream &);
Grid input(std::istream &, int);
} // namespace tcfp
