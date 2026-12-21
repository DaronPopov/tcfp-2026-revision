Bytes bytes(string s) {
  Bytes b;
  CHECK(s.size() % 2 == 0);
  for (size_t i = 0; i < s.size(); i += 2)
    b.push_back(hexq(s.substr(i, 2)));
  return b;
}
void hosts(fs::path w, fs::path d) {
  Host h;
  h.stub = true;
  ifstream f(w / "commands.log");
  for (line = 0; line < 48; line++) {
    CHECK(token(f) == "packet");
    auto s = token(f);
    s.erase(0, s.find_first_not_of('0'));
    int n = stoi(token(f));
    auto y = token(f);
    h.blocked = line == 11;
    CHECK(h.packet(bytes(s)) == bytes(y.substr(y.size() - n * 2)));
    for (int i = 0; i < 3; i++)
      token(f);
  }
  Machine m;
  Grid expected(49);
  for (line = 0; line < 256; line++) {
    int r = line / 16, c = line % 16;
    Tile x{line + 1, 0, 0, 0};
    bool valid = r < 7 && c < 7;
    if (valid)
      expected[r * 7 + c] = x;
    CHECK(m.load(r, c, x) == valid);
    CHECK(m.read(r, c) == (valid ? x : Tile{}));
    CHECK(m.x == expected);
  }
  ifstream words(d / "host.trace");
  string tmp;
  getline(words, tmp);
  int total = 0;
  for (line = 0; line < 256; line++) {
    Host a;
    a.stub = true;
    CHECK(token(words) == "word");
    auto s = token(words);
    CHECK(a.packet(bytes("500001" + s)) == Bytes{6});
    a.write(25, 1);
    CHECK(a.launches == 1 && a.ram[0] == Word(hexq(s)));
    total++;
    switch (line % 8) {
    case 0:
      a.write(25, 1);
      CHECK(a.launches == 2);
      total++;
      break;
    case 1:
      a.frameError(true);
      a.write(25, 1);
      CHECK(a.launches == 1 && a.ram.empty());
      break;
    case 2:
      a = Host{};
      a.write(25, 1);
      CHECK(!a.launches);
      break;
    case 3:
      a.write(26, 2);
      a.write(25, 1);
      CHECK(a.launches == 1 && (a.reg[25] & 4));
      break;
    case 4:
      a.blocked = true;
      a.write(25, 1);
      CHECK(a.launches == 1);
      break;
    case 5:
      CHECK(a.packet({80, 0, 0}) == Bytes{21});
      break;
    case 6:
      CHECK(a.packet({89, 17}).back() & 8);
      break;
    case 7:
      a.write(26, 0);
      a.write(25, 1);
      CHECK(a.launches == 1);
    }
  }
  CHECK(total == 288);
  Host a;
  a.stub = true;
  a.write(26, 1);
  a.write(25, 1);
  CHECK(a.launches == 0);
  Bytes p{80, 2, 0};
  p.resize(2051);
  CHECK(a.packet(p) == Bytes{6});
  a.write(25, 1);
  CHECK(a.launches == 512);
  CHECK(a.packet({80, 2, 1}) == Bytes{21});
  Host serial;
  CHECK(serial.read(3) == 100);
  serial.write(3, 1);
  serial.write(0, 1);
  CHECK(serial.read(2) == 1);
  serial.frameError(false);
  CHECK(serial.read(3) == 1);
  cout << "host packets 48 addresses 256 sequences 256\n";
}
void profiles(fs::path w, fs::path d) {
  using namespace alternate;
  hosts(w, d);
  ifstream f(w / "alloc.in");
  Pool pool;
  int prev = -1;
  for (line = 0; line < 69409; line++) {
    int run, a, b, c, e, j, g, h, k, l, m;
    CHECK(bool(f >> run >> a >> b >> c >> e >> j >> g >> h >> k >> l >> m));
    if (prev != run) {
      prev = run;
      pool = {};
    }
    auto x = pool.request(a, b, c, e, j);
    CHECK(x.grant == g && x.fail == h && x.error == l && x.free == m &&
          (!g || k == x.base));
  }
  ifstream z(d / "alternate.trace");
  string s;
  int rounds = 0;
  while (z >> s) {
    if (s == "sequence") {
      int i, j, k;
      z >> i >> j >> k;
      pool = {};
      rounds++;
    } else if (s == "alloc" || s == "release") {
      int sz, idx;
      z >> sz >> idx;
      auto r = pool.request(s == "alloc", sz, s == "release", idx, sz);
      CHECK(!r.error && !r.fail && (!r.grant || r.base == idx));
    } else
      break;
  }
  CHECK(rounds == 1000);
  for (int n : {65540, 131100}) {
    Scheduler scheduler;
    auto &queue = scheduler.queue;
    Word accepted = 0;
    for (line = 0; line < n; line++) {
      while (accepted < Word(n) &&
             queue.push({accepted, n == 65540 ? 0 : ~accepted, 0}))
        accepted++;
      auto d = scheduler.issue(false);
      auto v = d.wave;
      CHECK(d.id == std::uint8_t(line) && d.base == 0);
      scheduler.finish({}, {});
      CHECK(scheduler.readback[0]->header[1] == line &&
            Word(scheduler.readback[0]->header[2]) == v.sequence);
      CHECK(v.sample == Word(line) &&
            v.sequence == (n == 65540 ? 0 : ~Word(line)));
    }
    CHECK(queue.pending.empty());
  }
  Scheduler history;
  for (int i = 1; i <= 32; i++) {
    CHECK(history.queue.push({Word(i), ~Word(i), 0}));
    history.issue(false);
    auto old = history.readback[0];
    history.finish({}, {});
    CHECK(i == 1 ? !old : old->header[1] == i - 1);
    CHECK(history.readback[0]->header[1] == i);
  }
  Queue queue;
  for (Word i = 0; i < 8; i++)
    CHECK(queue.push({i, ~i, int(i % 4)}));
  CHECK(queue.pop(false).sample == 0);
  for (Word i : {3, 7, 2, 6, 1, 5, 4})
    CHECK(queue.pop(true).sample == i);
  ifstream af(w / "affine.in");
  for (line = 0; line < 256; line++) {
    auto raw = stoull(token(af), nullptr, 16);
    auto tag = q(af);
    Projection p;
    auto enc = token(af);
    enc.insert(0, 64 - enc.size(), '0');
    for (int i = 0; i < 8; i++)
      p.encoder[i] = hexq(enc.substr(56 - 8 * i, 8));
    p.bias = unpack(token(af));
    p.steps = q(af);
    p.eps = q(af);
    p.decoder = unpack(token(af));
    p.offset = q(af);
    p.early = q(af);
    p.recurrent = q(af);
    p.rounds = q(af);
    auto y = p.evaluate(raw, tag);
    string stack = token(af);
    stack.insert(0, 96 - stack.size(), '0');
    CHECK(stack ==
          pack(y.final) + pack(y.initial) + pack({tag + 0x20100, 3, 4, 0}));
    CHECK(y.scalar == q(af));
    CHECK(y.cv == q(af));
    CHECK(y.count == q(af));
  }
  cout << "allocator 69409 FIFO 65540 131100 affine 256\n";
}
