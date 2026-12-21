#pragma once
#include "model.hpp"
#include <deque>
#include <functional>
#include <optional>
namespace tcfp {
using Word = std::uint32_t;
using Bytes = std::vector<std::uint8_t>;
struct Host {
  std::array<Word, 32> reg{};
  Grid grid = Grid(49);
  std::vector<Word> ram;
  bool blocked = false, stub = false;
  Mask cycles = 0, launches = 0, budget = 100000000;
  Host();
  std::function<void(const Host &)> observe;
  Config config() const;
  void frameError(bool uploading);
  void write(int, Word);
  Word read(int) const;
  void execute(int first, int length, int repeat);
  Bytes packet(const Bytes &);

private:
  void launch();
  Tile get(int) const;
  void put(int, Tile);
};
namespace alternate {
struct Reply {
  bool grant, fail, error;
  int base, free;
};
struct Pool {
  std::array<int, 16> live{};
  Reply request(bool, int, bool, int, int);
};
struct Wave {
  Word sample, sequence;
  int qos;
};
struct Queue {
  std::deque<Wave> pending;
  bool push(Wave);
  Wave pop(bool priority);
};
struct Stack {
  Tile header, operand, final;
};
struct Dispatch {
  Wave wave;
  std::uint8_t id;
  int base;
};
struct Scheduler {
  Queue queue;
  Pool slots;
  std::array<std::optional<Stack>, 16> readback{};
  std::optional<Dispatch> active;
  std::uint8_t next = 0;
  Dispatch issue(bool priority);
  void finish(Tile operand, Tile final, Word metadata = 0);
};
struct Projection {
  std::array<Q, 8> encoder;
  Tile bias, decoder;
  Q offset;
  int steps, rounds;
  bool recurrent, early;
  Q eps;
  struct Result {
    Tile initial, final;
    Q scalar;
    bool cv;
    int count;
  };
  Result evaluate(Mask, int) const;
};
} // namespace alternate
} // namespace tcfp
