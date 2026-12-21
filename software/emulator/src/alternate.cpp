#include <stdexcept>
#include <tcfp/profiles.hpp>
namespace tcfp::alternate {
Reply Pool::request(bool alloc, int size, bool release, int base, int cls) {
  int chosen = -1;
  bool error = false;
  if (release) {
    error = base < 0 || base >= 16 || cls < 0 || cls > 4 ||
            live[base] != (1 << cls);
    if (!error)
      live[base] = 0;
  }
  int used = 0;
  for (int i = 0; i < 16; i++)
    if (live[i])
      used |= ((1 << live[i]) - 1) << i;
  if (!release && alloc && size >= 0 && size <= 4) {
    for (int span = 1 << size; span <= 16 && chosen < 0; span *= 2) {
      for (int i = 0; i < 16; i += span) {
        int mask = (1 << span) - 1;
        if (used & (mask << i))
          continue;
        if (span < 16 && !(used & (mask << (i ^ span))))
          continue;
        chosen = i;
        live[i] = 1 << size;
        break;
      }
    }
  }
  int free = 16;
  for (int len : live)
    free -= len;
  return {chosen >= 0, alloc && chosen < 0, error, std::max(chosen, 0), free};
}
Dispatch Scheduler::issue(bool priority) {
  if (active || queue.pending.empty())
    throw std::logic_error("not eligible");
  auto r = slots.request(true, 0, false, 0, 0);
  if (!r.grant)
    throw std::logic_error("no slot");
  active = Dispatch{queue.pop(priority), next++, r.base};
  return *active;
}
void Scheduler::finish(Tile operand, Tile final, Word metadata) {
  if (!active)
    throw std::logic_error("no active wave");
  auto d = *active;
  if (slots.request(false, 0, true, d.base, 0).error)
    throw std::logic_error("ownership lost");
  readback[d.base] =
      Stack{{wrap(metadata), wrap(d.wave.sample), wrap(d.wave.sequence), 0},
            operand,
            final};
  active.reset();
}
bool Queue::push(Wave v) {
  if (pending.size() == 8)
    return false;
  pending.push_back(v);
  return true;
}
Wave Queue::pop(bool priority) {
  if (pending.empty())
    throw std::underflow_error("queue");
  auto it = pending.begin();
  if (priority)
    it = std::max_element(it, pending.end(),
                          [](Wave a, Wave b) { return a.qos < b.qos; });
  Wave w = *it;
  pending.erase(it);
  return w;
}
Projection::Result Projection::evaluate(Mask raw, int tag) const {
  if (tag < 0 || tag > 3 || rounds < 0 || rounds > 255 || steps < 0 ||
      steps > 7)
    throw std::invalid_argument("alternate profile");
  Tile a{}, x{};
  for (int i = 0; i < 2; i++) {
    auto half = Q((raw >> (16 * i)) & 65535);
    a[i] = tag == 0   ? wrap(Word(raw >> (32 * i)))
           : tag == 1 ? wrap(U * half)
           : tag == 2 ? half
                      : 0;
  }
  auto dot = [](const Q *v, const Q *w) {
    return sat(Wide(mul(v[0], w[0])) + mul(v[1], w[1]));
  };
  for (int i = 0; i < 4; i++)
    x[i] = sat(Wide(dot(a.data(), encoder.data() + 2 * i)) + bias[i]);
  Tile initial = x;
  bool cv = false;
  int count = 0;
  for (int i = 0; i < (recurrent ? std::max(1, rounds) : 1) && !(early && cv);
       ++i)
    for (int k = 0; k < std::clamp(steps, 1, 4) && !(early && cv); ++k) {
      auto before = x[k];
      x[k] = sat(Wide(before) + x[(k + 1) % 4]);
      cv = mag(Wide(x[k]) - before) < eps;
      count++;
    }
  Q sum = sat(Wide(dot(x.data(), decoder.data())) +
              dot(x.data() + 2, decoder.data() + 2));
  return {initial, x, sat(Wide(sum) + offset), cv, count};
}
} // namespace tcfp::alternate
