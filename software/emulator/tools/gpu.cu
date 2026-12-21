// Restricted W01-064 stencil, identical bounded raw arithmetic to packed CPU.
#include <algorithm>
#include <chrono>
#include <cmath>
#include <cuda_runtime.h>
#include <iostream>
#include <numeric>
#include <stdexcept>
#include <vector>
#define GPU(op)                                                                \
  do {                                                                         \
    cudaError_t err = op;                                                      \
    if (err != cudaSuccess)                                                    \
      throw std::runtime_error(cudaGetErrorString(err));                       \
  } while (0)
__global__ void jacobi(const int *b, int *out) {
  __shared__ int s[2][49];
  int i = threadIdx.x, j = blockIdx.x * 49 + i, r = i / 7, c = i % 7;
  int north = (r + 6) % 7 * 7 + c, south = (r + 1) % 7 * 7 + c,
      east = r * 7 + (c + 1) % 7, west = r * 7 + (c + 6) % 7;
  int bias = i < 49 ? b[j] : 0;
  if (i < 49)
    s[0][i] = 0;
  for (int t = 0; t < 96; t++) {
    __syncthreads();
    int *a = s[t & 1];
    if (i < 49)
      s[1 - (t & 1)][i] = bias + 512 * ((a[north] >> 12) + (a[south] >> 12) +
                                        (a[east] >> 12) + (a[west] >> 12));
  }
  __syncthreads();
  if (i < 49)
    out[j] = s[0][i];
}
int main() try {
  using namespace std;
  double x[49];
  for (double &a : x)
    if (!(cin >> a) || abs(a) > 128 || !isfinite(a))
      return 2;
  cout << "batch,mode,median_us_batch,p95_us_batch,variance_us2,median_us_"
          "problem,samples\n";
  for (int n : {1, 16, 1024}) {
    vector<int> b(n * 49), h(n * 49), expected(n * 49), tmp(n * 49);
    for (int k = 0; k < n; k++)
      for (int i = 0; i < 49; i++)
        b[k * 49 + i] = int(nearbyint(x[i / 7 * 7 + (i % 7 + k) % 7] * 8192));
    for (int t = 0; t < 96; t++) {
      for (int k = 0; k < n; k++)
        for (int i = 0; i < 49; i++) {
          int r = i / 7, c = i % 7, j = k * 49 + i;
          auto a = [&](int rr, int cc) {
            return int(floor(
                expected[k * 49 + (rr + 7) % 7 * 7 + (cc + 7) % 7] / 4096.));
          };
          tmp[j] = b[j] + 512 * (a(r - 1, c) + a(r + 1, c) + a(r, c + 1) +
                                 a(r, c - 1));
        }
      expected.swap(tmp);
    }
    int *u, *v;
    size_t bytes = h.size() * sizeof(int);
    GPU(cudaMalloc(&u, bytes));
    GPU(cudaMalloc(&v, bytes));
    GPU(cudaMemcpy(u, b.data(), bytes, cudaMemcpyHostToDevice));
    for (bool transfer : {false, true}) {
      vector<double> times;
      for (int rep = -5; rep < 25; rep++) {
        GPU(cudaDeviceSynchronize());
        auto start = chrono::steady_clock::now();
        if (transfer)
          GPU(cudaMemcpy(u, b.data(), bytes, cudaMemcpyHostToDevice));
        jacobi<<<n, 64>>>(u, v);
        GPU(cudaGetLastError());
        if (transfer)
          GPU(cudaMemcpy(h.data(), v, bytes, cudaMemcpyDeviceToHost));
        GPU(cudaDeviceSynchronize());
        auto us =
            chrono::duration<double, micro>(chrono::steady_clock::now() - start)
                .count();
        if (!transfer)
          GPU(cudaMemcpy(h.data(), v, bytes, cudaMemcpyDeviceToHost));
        if (h != expected)
          return 1;
        if (rep >= 0)
          times.push_back(us);
      }
      sort(times.begin(), times.end());
      double m = accumulate(times.begin(), times.end(), 0.) / 25, ss = 0;
      for (double a : times)
        ss += (a - m) * (a - m);
      cout << n << ',' << (transfer ? "transfers" : "resident") << ','
           << times[12] << ',' << times[23] << ',' << ss / 24 << ','
           << times[12] / n << ",25\n";
    }
    GPU(cudaFree(u));
    GPU(cudaFree(v));
  }
} catch (const std::exception &e) {
  std::cerr << e.what();
  return 4;
}
