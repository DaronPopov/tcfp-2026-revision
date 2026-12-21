set -e
cd emulator
d=../build/diff$1
b=../build/opt
python3 tools/newgrid.py $d
python3 tools/sim.py $d gridtrace
$b/replay $d
python3 tools/extra.py $d
python3 tools/sim.py $d extras
python3 tools/observe.py $d
$b/replay ../build/legacy$1 $d $d/edges.csv
