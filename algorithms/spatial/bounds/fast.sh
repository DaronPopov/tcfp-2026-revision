set -euo pipefail
a=algorithms/spatial/bounds
g++ -O3 -march=native -std=c++20 -Wno-return-type "$a/fast.cpp" -o "$1/fast"
PYTHONPATH="$a" python3 -B -c 'from work import *; from moments import inputs;print(3,257,29,*sum(list(inputs())[2][1],[]))' | taskset -c "${CPU:-10}" "$1/fast"
