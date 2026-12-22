set -eu
unset PYTHONOPTIMIZE
export PYTHONDONTWRITEBYTECODE=1
d=$(mktemp -d)
echo "Offline simulator $d" >&2
g++ -std=c++20 -O1 -Isoftware/emulator/include TCFP-H01/software/oracle.cpp software/emulator/src/model.cpp -o "$d/oracle"
for n in 2 7; do
  python3 algorithms/spatial/reuse/movement/replay.py "$n" "$d"
done
