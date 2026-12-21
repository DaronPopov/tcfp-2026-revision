set -eu
export YOSYS=${YOSYS:-$HOME/oss-cad-suite/bin/yosys}
i=$1
bash scripts/legacy.sh "$i" >build/leg$i.log 2>&1 &
a=$!
bash scripts/programs.sh "$i" >build/programs$i.log 2>&1 &
b=$!
python3 scripts/retention.py build/form$i >qualification/logs/commit$i.log
(cd emulator && python3 tools/sim.py ../build/form$i capabilities && python3 tools/precision.py ../build/mac$i) >build/precision$i.log
bash scripts/replay.sh "$i" >build/replay$i.log 2>&1
wait "$a"
wait "$b"
