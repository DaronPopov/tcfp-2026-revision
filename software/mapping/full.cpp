#include <chrono>
#include <cmath>
#include <iomanip>
#include <iostream>
#include <numeric>
#include <stdexcept>
#include <tcfp/model.hpp>
using namespace std;
using namespace tcfp;
using Vec = vector<double>;
double dot(const Vec &a, const Vec &b) {
  return inner_product(a.begin(), a.end(), b.begin(), 0.);
}
struct Problem {
  int side, n;
  Vec b;
  vector<array<int, 4>> tap;
  Problem(int width, const Vec &base, int offset)
      : side(width), n(width * width), b(n), tap(n) {
    for (int i = 0; i < n; i++) {
      b[i] = base[(i / side % 7) * 7 + (i % side + offset) % 7];
      int r = i / side, k = i % side;
      tap[i] = {((r + side - 1) % side) * side + k, ((r + 1) % side) * side + k,
                r * side + (k + 1) % side, r * side + (k + side - 1) % side};
    }
  }
  Vec apply(const Vec &x) const {
    Vec y(n);
    for (int i = 0; i < n; i++) {
      auto [a, b1, c, d] = tap[i];
      y[i] = 8 * x[i] - x[a] - x[b1] - x[c] - x[d];
    }
    return y;
  }
  double residual(const Vec &x) const {
    auto r = apply(x);
    for (int i = 0; i < n; i++)
      r[i] -= b[i];
    return sqrt(dot(r, r) / dot(b, b));
  }
  Vec conventional(int iterations) const {
    Vec x(n), y(n);
    for (int k = 0; k < iterations; k++) {
      for (int i = 0; i < n; i++) {
        auto [a, b1, c, d] = tap[i];
        y[i] = (b[i] + x[a] + x[b1] + x[c] + x[d]) * .125;
      }
      swap(x, y);
    }
    return x;
  }
  Vec fixed(bool general, int iterations) const {
    Vec result(n);
    if (general) {
      Grid g(n);
      for (int i = 0; i < n; i++)
        g[i][3] = Q(nearbyint(b[i] * 8192));
      Config c;
      c.op = 1;
      c.nonlinear = 2;
      c.limit = iterations;
      c.weights.fill(8192);
      auto y = run(g, side, c);
      for (int i = 0; i < n; i++)
        result[i] = y.x[i][0] / 65536.;
    } else {
      vector<Q> x(n), y(n), bias(n);
      for (int i = 0; i < n; i++)
        bias[i] = Q(nearbyint(b[i] * 8192));
      // |b|<=128 and row sum 1/2 imply |x|<33. No saturation possible.
      for (int k = 0; k < iterations; k++) {
        for (int i = 0; i < n; i++) {
          auto [a, b1, c, d] = tap[i];
          y[i] = bias[i] + ((x[a] >> 3) + (x[b1] >> 3) + (x[c] >> 3) +
                                  (x[d] >> 3));
        }
        swap(x, y);
      }
      for (int i = 0; i < n; i++)
        result[i] = x[i] / 65536.;
    }
    return result;
  }
  Vec cholesky() const {
    Vec a(n * n), x = b;
    for (int i = 0; i < n; i++) {
      a[i * n + i] = 8;
      for (int j : tap[i])
        a[i * n + j] = -1;
    }
    for (int i = 0; i < n; i++) {
      for (int j = 0; j <= i; j++) {
        double t = a[i * n + j];
        for (int k = 0; k < j; k++)
          t -= a[i * n + k] * a[j * n + k];
        a[i * n + j] = i == j ? sqrt(t) : t / a[j * n + j];
      }
      for (int j = 0; j < i; j++)
        x[i] -= a[i * n + j] * x[j];
      x[i] /= a[i * n + i];
    }
    for (int i = n - 1; i >= 0; i--) {
      for (int j = i + 1; j < n; j++)
        x[i] -= a[j * n + i] * x[j];
      x[i] /= a[i * n + i];
    }
    return x;
  }
  Vec cg(int &steps) const {
    Vec r = b, p = b, x(n);
    double norm = dot(b, b), old = norm;
    steps = 0;
    while (old > 1e-4 * norm && steps < 96) {
      Vec ap = apply(p);
      double alpha = old / dot(p, ap);
      for (int i = 0; i < n; i++) {
        x[i] += alpha * p[i];
        r[i] -= alpha * ap[i];
      }
      double now = dot(r, r);
      for (int i = 0; i < n; i++)
        p[i] = r[i] + now / old * p[i];
      old = now;
      steps++;
    }
    return x;
  }
  Vec solve(string name, int &count) const {
    count = 96;
    if (name == "cg")
      return cg(count);
    if (name == "direct") {
      count = 1;
      return cholesky();
    }
    if (name == "float")
      return conventional(count);
    if (name == "float_stop" || name == "packed_stop") {
      // Same external residual test for both, recompute neither trajectory.
      Vec x(n), y(n);
      count = 0;
      while (count < 96) {
        for (int i = 0; i < n; i++) {
          auto [a, b1, c, d] = tap[i];
          if (name == "float_stop")
            y[i] = (b[i] + x[a] + x[b1] + x[c] + x[d]) * .125;
          else
            y[i] = (nearbyint(b[i] * 8192) +
                    (floor(8192 * x[a]) + floor(8192 * x[b1]) +
                           floor(8192 * x[c]) + floor(8192 * x[d]))) /
                   65536.;
        }
        swap(x, y);
        count++;
        if (residual(x) <= .01)
          break;
      }
      return x;
    }
    return fixed(name == "model", count);
  }
};
int main() {
  Vec b(49);
  for (double &v : b)
    if (!(cin >> v) || !isfinite(v) || abs(v) > 128)
      return 2;
  double checksum = 0;
  cout << setprecision(14)
       << "method,side,batch,iterations,max_residual,max_relative_gap,median_"
          "us_per_problem,p95_us,variance_us2,samples\n";
  for (auto [width, batch] : {pair{7, 1}, pair{7, 16}, pair{28, 1}}) {
    vector<Problem> group;
    for (int j = 0; j < batch; j++)
      group.emplace_back(width, b, j);
    for (auto &p : group)
      if (width == 7 && p.fixed(true, 96) != p.fixed(false, 96))
        return 1;
    for (string name : {"model", "packed", "float", "packed_stop", "float_stop",
                        "direct", "cg"}) {
      if (width > 7 && (name == "model" || name == "direct"))
        continue;
      int count = 0;
      double worst = 0, gap = 0;
      for (auto &p : group) {
        auto x = p.solve(name, count);
        worst = max(worst, p.residual(x));
        if (width == 7) {
          auto sol = p.cholesky();
          Vec err = x;
          for (int i = 0; i < p.n; i++)
            err[i] -= sol[i];
          gap = max(gap, dot(err, p.apply(err)) / dot(sol, p.b));
        }
      }
      Vec times;
      for (int rep = -3; rep < 25; rep++) {
        int loops = batch == 1 && width == 7 ? 32 : 3;
        auto t = chrono::steady_clock::now();
        for (int k = 0; k < loops; k++)
          for (auto &p : group) {
            auto y = p.solve(name, count);
            checksum += accumulate(y.begin(), y.end(), 0.);
          }
        auto us =
            chrono::duration<double, micro>(chrono::steady_clock::now() - t)
                .count() /
            (batch * loops);
        if (rep >= 0)
          times.push_back(us);
      }
      sort(times.begin(), times.end());
      double mean = accumulate(times.begin(), times.end(), 0.) / times.size(),
             var = 0;
      for (double t : times)
        var += (t - mean) * (t - mean);
      cout << name << ',' << width << ',' << batch << ',' << count << ','
           << worst << ',';
      if (width == 7)
        cout << gap;
      cout << ',' << times[12] << ',' << times[23] << ',' << var / 24 << ','
           << times.size() << '\n';
    }
  }
  cerr << "consumed " << setprecision(16) << checksum << '\n';
}
