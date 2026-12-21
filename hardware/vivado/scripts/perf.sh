set -e
PYTHONPATH=mapping python3 -c 'from mapping import *;print(*field(manifest["cases"][64])[1])' >build/rhs
g++ -O3 -DNDEBUG -std=c++20 -Iemulator/include mapping/full.cpp build/opt/libfabric.a -o build/wide
for f in emulator/tools/gpu mapping/full; do
 nvcc -std=c++20 -O3 -arch=sm_86 $f.cu -o build/$(basename $f)
done
for b in opt/bench wide gpu full;do
 timeout 240 build/$b <build/rhs >qualification/$(basename $b).csv
done
