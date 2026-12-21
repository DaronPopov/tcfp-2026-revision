set -eu
cm=${CMAKE:-/usr/bin/cmake}
"$cm" -S emulator -B build/san -DCMAKE_BUILD_TYPE=Debug -DCMAKE_CXX_COMPILER=clang++ -DCMAKE_CXX_FLAGS="-O1 -fsanitize=address,undefined -fno-sanitize-recover=all"
"$cm" --build build/san -j4
for mode in opt san;do
 (cd build/$mode && /usr/bin/ctest --output-on-failure)
done
timeout 600 build/san/replay build/legacy1 build/diff1 build/san/edges.csv
cmp build/san/edges.csv build/diff1/edges.csv
