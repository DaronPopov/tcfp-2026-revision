#include <stdexcept>
#include <tcfp/profiles.hpp>
namespace tcfp {
Host::Host() {
  reg[3] = 100;
  reg[6] = 1;
  reg[11] = 256;
  reg[14] = 16384;
  reg[28] = 0xff0200;
}
static int site(int a) {
  int r = a >> 4, c = a & 15;
  return r >= 0 && r < 7 && c < 7 ? 7 * r + c : -1;
}
Tile Host::get(int a) const { return site(a) < 0 ? Tile{} : grid[site(a)]; }
void Host::put(int a, Tile x) {
  if (site(a) >= 0)
    grid[site(a)] = x;
}
Config Host::config() const {
  Config c;
  c.decode(reg[4]);
  c.limit = reg[3];
  c.tag = reg[5];
  c.it = reg[6];
  c.eps = wrap(reg[11]);
  c.amp = wrap(reg[12]);
  c.phase = reg[13] & 255;
  c.en = (reg[13] >> 8) & 1;
  c.nonlinear = ((reg[13] >> 9) & 1) | (reg[29] << 1);
  c.floor = wrap(reg[14]);
  for (int i = 0; i < 4; i++)
    c.weights[i] = wrap(reg[7 + i]);
  c.validate();
  return c;
}
void Host::launch() {
  if (blocked) {
    reg[25] |= 4;
    return;
  }
  launches++;
  reg[1] = 4;
  if (stub) {
    reg[2] = 1;
    return;
  }
  auto c = config();
  reg[2] = 0;
  do {
    if (!budget)
      throw std::runtime_error("timeout");
    --budget;
    auto result = step(grid, 7, c);
    cycles += result.clocks;
    grid = std::move(result.x);
    reg[2]++;
    if (observe)
      observe(*this);
    if (result.cv) {
      reg[1] |= 2;
      break;
    }
  } while (reg[2] < reg[3]);
}
void Host::execute(int first, int n, int reps) {
  if (first < 0 || n < 1 || reps < 1 || reps > 65535 || blocked ||
      Wide(first) + n > Wide(ram.size())) {
    reg[25] |= 4;
    return;
  }
  reg[25] = 0;
  for (int r = 0; r < reps; r++)
    for (int i = first; i < first + n; i++) {
      Config c;
      c.decode(ram[i]);
      reg[27] = i;
      reg[4] = ram[i] & 1023;
      reg[6] = c.it;
      reg[12] = c.amp;
      reg[13] = (reg[13] & 512) + 256 * c.en + c.phase;
      reg[14] = c.floor;
      launch();
    }
  reg[25] = 2;
}
void Host::frameError(bool uploading) {
  if (uploading) {
    ram.clear();
    reg[26] = 0;
  }
}
Word Host::read(int i) const {
  i &= 31;
  if (i==29) return 0x04010000u | reg[29];
  if (i >= 21 && i <= 24)
    return Word(get(reg[20])[i - 21]);
  if (i == 1)
    return reg[1] | blocked;
  return !i || i > 28 ? 0xdeadbeef : reg[i];
}
void Host::write(int i, Word v) {
  i &= 31;
  if (blocked && i != 20 && i != 25) {
    reg[25] |= 4;
    return;
  }
  switch (i) {
  case 29:
    if ((v >> 2)==0x01004000) reg[29]=v & 3;
    break;
  case 0:
    if (v & 2)
      put(reg[15],
          {wrap(reg[16]), wrap(reg[17]), wrap(reg[18]), wrap(reg[19])});
    if (v & 1)
      launch();
    break;
  case 3:
    reg[i] = v & 65535;
    break;
  case 4:
  case 13:
    reg[i] = v & 1023;
    break;
  case 5:
  case 6:
  case 15:
  case 20:
    reg[i] = v & 255;
    break;
  case 25:
    if (v & 2)
      reg[25] = 0;
    if (v & 1)
      execute(0, reg[26], 1);
    break;
  case 26:
    reg[27] = 0;
    reg[25] &= ~2u;
    reg[i] = v & 65535;
    if (reg[i] > ram.size()) {
      reg[i] = 0;
      reg[25] |= 4;
    }
    break;
  default:
    if (i >= 7 && i <= 19)
      reg[i] = v;
  }
}
Bytes Host::packet(const Bytes &in) {
  Bytes out;
  size_t pos = 0;
  auto take = [&](int n = 1) {
    Word v = 0;
    while (n--) {
      if (pos >= in.size())
        throw std::invalid_argument("short packet");
      v = v * 256 + in[pos++];
    }
    return v;
  };
  auto send = [&](Word v) {
    for (int i = 24; i >= 0; i -= 8)
      out.push_back(std::uint8_t(v >> i));
  };
  auto readGrid = [&](const auto &addresses) {
    for (auto a : addresses)
      for (Q q : get(a))
        send(Word(q));
  };
  int cmd = take();
  auto err = [&]() {
    reg[25] = 4;
    reg[1] &= 2;
    send((reg[2] << 16) | 8 | (reg[1] & 2) | blocked);
    return out;
  };
  auto status = [&]() { send((reg[2] << 16) | reg[1] | ((reg[25] & 4) << 1)); };
  if (cmd == 'R') {
    send(read(take()));
  } else if (cmd == 'W' || cmd == 'B') {
    int n = cmd == 'W' ? 1 : take();
    if (!n)
      return {21};
    while (n--) {
      int addr = take();
      write(addr, take(4));
    }
    out = {6};
  } else if (cmd == 'P' || cmd == 'X') {
    int tag = 0, lim = 1;
    if (cmd == 'X') {
      tag = take();
      lim = take(2);
    }
    int n = take(2);
    if (!n || n > 512 || (cmd == 'X' && blocked)) {
      reg[25] |= 4;
      return cmd == 'P' ? Bytes{21} : err();
    }
    frameError(true);
    std::vector<Word> words;
    while (n--)
      words.push_back(take(4));
    ram = std::move(words);
    reg[26] = Word(ram.size());
    reg[27] = 0;
    reg[25] &= ~2u;
    if (cmd == 'P')
      out = {6};
    else {
      reg[5] = tag;
      reg[3] = std::max(1, lim);
      execute(0, reg[26], 1);
      status();
    }
  } else if (cmd == 'Y' || cmd == 'Z' || cmd == 'Q' || cmd == 'L') {
    int count = take();
    bool exec = cmd == 'Y' || cmd == 'Z';
    if (!count || blocked || (cmd == 'Y' && count > 16))
      return exec ? err() : Bytes{21};
    struct Job {
      int tag, lim, first, n, reps;
    };
    std::vector<Job> jobs;
    if (exec)
      for (int i = 0; i < (cmd == 'Y' ? count : 1); i++) {
        Job j{int(take()), int(take(2)), int(take(2)), int(take(2)),
              int(take(2))};
        if (!j.n || !j.reps || j.n + j.first > int(ram.size()))
          return err();
        jobs.push_back(j);
      }
    std::vector<int> addresses;
    if (cmd != 'Y')
      while (count--) {
        int addr = take();
        addresses.push_back(addr);
        if (cmd != 'Q') {
          Tile x;
          for (auto &q : x)
            q = wrap(take(4));
          put(addr, x);
        }
      }
    if (exec) {
      for (auto j : jobs) {
        reg[5] = j.tag;
        reg[3] = std::max(1, j.lim);
        reg[26] = j.n;
        execute(j.first, j.n, j.reps);
      }
      status();
    } else
      out = {6};
    if (cmd == 'Q' || cmd == 'Z')
      readGrid(addresses);
  } else
    throw std::invalid_argument("unsupported command");
  if (pos != in.size())
    throw std::invalid_argument("trailing bytes");
  return out;
}
} // namespace tcfp
