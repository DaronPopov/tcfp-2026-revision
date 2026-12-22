set -eu
a=algorithms/spatial/features
g++ -std=c++20 -O1 -Isoftware/emulator/include TCFP-H01/software/oracle.cpp software/emulator/src/model.cpp -o "$1/oracle"
python3 -B "$a/sweep.py" "$1/oracle" "$1"
