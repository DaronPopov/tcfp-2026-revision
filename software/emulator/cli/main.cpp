#include <fstream>
#include <iomanip>
#include <iostream>
#include <tcfp/profiles.hpp>
using namespace tcfp;
using namespace std;
void show(const Grid &g) {
  for (auto t : g)
    cout << ' ' << pack(t);
  cout << '\n';
}
int main(int argc, char **argv) try {
  if (argc == 2 && string(argv[1]) == "profile") {
    cout << "TCFP/v1 A200T 7x7 phase field coupling bias Q16.16 11.765ns; "
            "alternate functional only\n";
    return 0;
  }
  if (argc != 3)
    return 2;
  string mode = argv[1];
  ifstream f(argv[2]);
  if (!f)
    return 4;
  if (mode == "program") {
    Host h;
    string s;
    h.observe = [](const Host &a) {
      cout << "step " << a.cycles;
      show(a.grid);
    };
    while (f >> s) {
      if (s.size() % 2)
        throw invalid_argument("odd packet");
      Bytes b;
      for (size_t i = 0; i < s.size(); i += 2)
        b.push_back(hexq(s.substr(i, 2)));
      auto response = h.packet(b);
      cout << "reply ";
      for (auto v : response)
        cout << hex << setw(2) << setfill('0') << int(v);
      cout << dec << '\n';
    }
    return 0;
  }
  auto c = config(f);
  auto g = input(f, 7);
  string extra;
  if (f >> extra)
    return 2;
  if (mode == "validate")
    return 0;
  if (mode == "cycle") {
    Machine m;
    m.x = g;
    cout << "v1_edge,status,steps,pulses,sticky,div_start,div_done,site0,all_"
            "tiles_on_done\n";
    for (int t = 0; t < 2000000; t++) {
      m.tick(false, t ? nullptr : &c);
      cout << t << ',' << m.status() << ',' << m.count << ',' << m.pulses << ','
           << m.completed << ',' << m.div_start << ',' << m.div_done << ','
           << pack(m.x[0]) << ',';
      if (m.done()) {
        for (auto tile : m.x)
          cout << pack(tile);
        cout << "\n";
        return 0;
      }
      cout << "\n";
    }
    return 3;
  }
  if (mode != "step" && mode != "run")
    return 2;
  if (mode == "step")
    c.limit = 1;
  auto y = run(g, 7, c);
  cout << y.count << ' ' << y.clocks << ' ' << (y.cv ? "convergence" : "limit");
  show(y.x);
} catch (const exception &e) {
  cerr << e.what() << '\n';
  return string(e.what()) == "timeout" ? 3 : 2;
}
