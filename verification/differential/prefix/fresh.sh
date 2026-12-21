set -euo pipefail
unset DISPLAY WAYLAND_DISPLAY
export CUDA_VISIBLE_DEVICES="" PYTHONDONTWRITEBYTECODE=1
export PATH="$HOME/oss-cad-suite/bin:$PATH"
root=$PWD
d=$(mktemp -d "$NER_WORK/tests.XXXXXXXX")
echo "$d"
files=$(awk -v r="$root" '/ rtl\// {printf "%s/../NER-04/%s ",r,$2}' results/closure)
(cd ../NER-04; grep ' rtl/' ../NER-06/results/closure | sha256sum -c --quiet)
cmake -S ../NER-04/emulator -B "$d/cli" -DCMAKE_BUILD_TYPE=Release
cmake --build "$d/cli" --target tcfp --parallel 1
python3 -B tests/recover_cli.py "$d/cli/tcfp"
(
 cd "$d"
 verilator --binary -j 1 --timing --top bench -Wno-fatal $files "$root/verification/system.v" "$root/tests/bench.sv"
 for name in stim negative alg;do
   cp "$root/fixtures/$name" stim
   /usr/bin/time -v obj_dir/Vbench > "$name.out"
 done
)
events(){ LC_ALL=C grep -E '^[BPIASCDTLE] '; }
for pair in 'stim events' 'negative negative'; do
 read -r name saved <<< "$pair"
 gzip -dc "results/$saved.gz" | events > "$d/expected"
 events < "$d/$name.out" | cmp - "$d/expected"
 echo "Matched every $name event"
done
python3 -B tests/negative.py "$d/negative.out" | cmp - results/negative.log
PYTHONPATH=tests python3 -B algorithms/cases.py "$d/cli/tcfp" "$d/alg.out" | cmp - results/algvl.csv
gzip -n -c "$d/alg.out" >results/alg-events.gz
echo "Matched seven families, 112 runs"
export PATH=/usr/bin:$PATH
for mode in iv xs;do
 bash tests/sim.sh "$mode" fixtures/golden > "$d/$mode.log" 2>&1 || { tail -20 "$d/$mode.log";exit 1; }
 out=$(head -1 "$d/$mode.log")
 events < "$out/out" |cmp - results/gold.trace
 echo "Matched golden traces in $mode"
done
