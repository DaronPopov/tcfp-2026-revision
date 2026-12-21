#include <filesystem>
#include <fstream>
#include <iostream>
#include <sstream>
#include <tcfp/profiles.hpp>
using namespace tcfp;
namespace fs = std::filesystem;
using namespace std;
static int line;
#define CHECK(x)                                                               \
  do {                                                                         \
    if (!(x))                                                                  \
      throw runtime_error(string(#x) + " row " + to_string(line) + " code " +  \
                          to_string(__LINE__));                                \
  } while (false)
string token(istream &f) {
  string s;
  CHECK(bool(f >> s));
  return s;
}
Q q(istream &f) { return hexq(token(f)); }
Tile tile(istream &f) {
  Tile v;
  for (auto &a : v)
    a = q(f);
  return v;
}
void arith(istream &f, int n) {
  for (line = 0; line < n; line++) {
    Q a = q(f), b = q(f);
    for (Q v :
         {sat(Wide(a) + b), wrap(Wide(a) + b), sat(Wide(a) - b), mul(a, b),
          wrap(Wide(a) * b >> 16), narrow(a, b), divide(a, b), Q(b ? 49 : 0)})
      CHECK(v == q(f));
  }
  cout << "pairs " << n << '\n';
}
void cores(istream &f, int n) {
  for (line = 0; line < n; line++) {
    auto x = unpack(token(f));
    Config c{q(f), q(f), q(f), q(f), q(f), q(f),
             q(f), q(f), q(f), q(f), q(f), q(f)};
    auto y = local(x, c);
    CHECK(y.x == unpack(token(f)));
    CHECK(y.cv == q(f));
    CHECK(y.clocks == q(f));
    if (n == 3341 && line >= 2061 && line < 2317) {
      int j = line - 2061;
      Config other{j, j % 8, 1, j % 2, j % 4, (j >> 2) % 4, (j >> 4) % 4,
                   1, j,     j, j,     0};
      auto prior = local({Q(L), ~j, 7, j}, other);
      CHECK(prior.clocks <= 60);
      auto again = local(x, c);
      CHECK(again.x == y.x && again.cv == y.cv && again.clocks == y.clocks);
    }
  }
  cout << "cores " << n << '\n';
}
void basic(fs::path w, fs::path d) {
  ifstream a(w / "arith"), b(w / "lut"), c(w / "local"), e(w / "cross"),
      p(w / "couple"), z(d / "extras.out");
  arith(a, 60324);
  arith(z, 100000);
  for (line = 0; line < 10389; line++) {
    auto phase = q(b), v = q(b);
    CHECK(sine(phase) == q(b));
    CHECK(hyper(v) == q(b));
  }
  cores(c, 3341);
  cores(e, 4193);
  cores(z, 4096);
  for (line = 0; line < 1152; line++) {
    auto x = tile(p), wt = tile(p);
    int mode = q(p);
    CHECK(couple(x, wt, mode) == q(p));
  }
  cout << "lut 10389 mac 1152\n";
}
void grids(fs::path w) {
  for (int n : {1, 2, 3, 7}) {
    ifstream linear(w / ("grid" + to_string(n))),
        matrix(w / ("matrix" + to_string(n))),
        snap(w / ("snapshot" + to_string(n) + ".log"));
    string head;
    getline(snap, head);
    for (line = 0; line < 76; line++) {
      auto &f = line < 8 ? linear : matrix;
      Config c;
      c.micro = 1;
      c.a = 2;
      c.b = 1;
      c.weights = tile(f);
      c.op = line >= 8 && line < 60 ? 4 : 3;
      c.nonlinear = line >= 60;
      Grid x = input(f, n);
      for (int k = 0; k < (line < 8 ? 8 : 3); k++) {
        auto y = step(x, n, c);
        CHECK(y.x == input(f, n));
        x = y.x;
      }
    }
    Config c;
    c.op = 3;
    c.a = 2;
    c.b = 1;
    c.micro = 1;
    c.limit = 8;
    c.weights[0] = 65536;
    Grid g(n * n);
    CHECK(run(g, n, c).x == g);
    c.eps = 1;
    CHECK(run(g, n, c).count == 1);
    c.eps = 0;
    c.nonlinear = 1;
    for (int i = 0; i < n * n; i++)
      g[i][0] = (i + 1) * 4096;
    for (int k = 1; k <= 8; k++) {
      g = step(g, n, c).x;
      for (int i = 0; i < n * n; i++) {
        CHECK(token(snap) == "snapshot");
        CHECK(stoi(token(snap)) == k);
        CHECK(stoi(token(snap)) == i);
        CHECK(g[i] == unpack(token(snap)));
      }
    }
  }
  Machine m;
  Config c;
  c.op = 4;
  c.micro = 1;
  c.a = 2;
  c.b = 1;
  c.limit = 2;
  c.eps = 1;
  for (line = 0; line < 50; line++) {
    for (int i = 0; i < 49; i++)
      CHECK(m.load(i / 7, i % 7,
                   {line == i ? 0
                    : i % 2   ? 65536
                              : Q(H),
                    i % 2 ? 65536 : 0, 65536, 0}));
    m.tick(false, &c);
    int t = 0;
    while (!m.done() && t < 143) {
      m.tick();
      t++;
    }
    CHECK(t == (line == 49 ? 71 : 142) && m.cv);
    m.tick();
  }
  Machine one(1);
  c = {};
  c.op = 3;
  c.limit = 65535;
  one.tick(false, &c);
  for (int i = 1; i <= 1245165; i++) {
    CHECK(one.busy());
    one.tick();
  }
  CHECK(one.done() && one.count == 65535);
  for (int offset = 0; offset <= 61; offset++) {
    one.tick(true);
    c.op = 4;
    c.b = 1;
    one.load(0, 0, {1, 1, 1, 1});
    one.tick(false, &c);
    for (int t = 0; t < offset + 9; t++)
      one.tick();
    one.tick(true);
    CHECK(!one.status() && !one.pulses && !one.completed && one.x[0] == Tile{});
  }
  cout << "original grids and mixed and max limit matched\n";
}
Mask mask(istream &f) {
  auto s = token(f);
  CHECK(s.size() == 13 &&
        s.find_first_not_of("0123456789abcdefABCDEF") == string::npos);
  return stoull(s, nullptr, 16);
}
void edges(fs::path w, ostream *log = nullptr) {
  if (log)
    *log << "id,edge,status,count,pulses,sticky,div_start,div_done,commits\n";
  ifstream data(w / "grid.dat"), ref(w / "gridtrace.out");
  int total = 0, commits = 0;
  while (data >> ws && !data.eof()) {
    auto c = config(data);
    int abort = q(data);
    auto g = input(data, 7);
    Machine m;
    m.x = g;
    for (int t = 0;; t++) {
      line = total++;
      CHECK(t < 2000);
      bool reset = abort && abort == t;
      auto previous = m.pulses;
      m.tick(reset, t == 0 || t == 3 ? &c : nullptr);
      CHECK(m.accepted == (t == 0));
      if (log)
        *log << commits << ',' << t << ',' << m.status() << ',' << m.count
             << ',' << m.pulses << ',' << m.completed << ',' << m.div_start
             << ',' << m.div_done << ',';
      auto id = q(ref);
      CHECK(id == commits);
      CHECK(q(ref) == t);
      CHECK(q(ref) == m.status());
      CHECK(q(ref) == m.count);
      CHECK(mask(ref) == m.pulses);
      CHECK(mask(ref) == m.completed);
      CHECK(q(ref) == m.div_start);
      CHECK(q(ref) == m.div_done);
      for (int i = 0; i < 49; i++)
        if (reset || (previous >> i & 1)) {
          auto expected = unpack(token(ref));
          CHECK(expected == m.x[i]);
          if (log)
            *log << i << ":" << pack(m.x[i]) << " ";
          CHECK(unpack(pack(expected)) == expected);
        }
      if (log)
        *log << "\n";
      if (m.done()) {
        auto y = run(g, 7, c);
        CHECK(y.x == m.x && y.count == m.count && y.cv == m.cv &&
              y.clocks == Mask(t));
        break;
      }
      if (reset)
        break;
    }
    commits++;
  }
  CHECK(token(ref) == "end" && stoi(token(ref)) == commits);
  cout << "sequences " << commits << " edges " << total << "\n";
}
#include "profiles.inc"
int main(int argc, char **argv) try {
  if (argc == 2) {
    edges(argv[1]);
    return 0;
  }
  if (argc != 3 && argc != 4)
    return 3;
  basic(argv[1], argv[2]);
  grids(argv[1]);
  ofstream out;
  if (argc == 4) {
    out.open(argv[3]);
    CHECK(out.good());
  }
  edges(argv[2], argc == 4 ? &out : nullptr);
  if (argc == 4) {
    out.close();
    CHECK(out.good());
  }
  profiles(argv[1], argv[2]);
  cout << "PASS\n";
} catch (const exception &e) {
  cerr << e.what() << '\n';
  return 1;
}
