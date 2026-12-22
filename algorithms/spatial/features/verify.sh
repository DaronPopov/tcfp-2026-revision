set -euo pipefail
export PYTHONDONTWRITEBYTECODE=1
unset PYTHONOPTIMIZE
a=algorithms/spatial/features
d=$(mktemp -d)
echo "Temporary records $d" >&2
for m in 0 1; do
    export A05_MASKED=$m
    r=research/features
    if ((m)); then r=$r/masked; fi
    mkdir "$d/$m"
    python3 "$a/controls.py" | cmp - "$r/controls.txt"
    bash "$a/rtl.sh" | cmp - "$r/rtl.jsonl"
    bash "$a/generate.sh" "$d/$m" | cmp - "$r/sweep.jsonl"
    python3 "$a/analysis.py" | cmp - "$r/cost.csv"
    if ((!m)); then python3 "$a/analysis.py" plot | cmp - "$r/comparison.svg"; fi
    bash "$a/bench.sh" "$d/$m" > "$d/$m/new.csv"
    cut -d, -f1-7 "$d/$m/new.csv" | cmp - <(cut -d, -f1-7 "$r/host.csv")
done
A05_MASKED=0 python3 "$a/boundaries.py" | cmp - research/features/boundaries.txt
bash formal/features/build.sh | cmp - research/features/axioms.txt
echo 'PASS both schedules, fixture RTL, emulator sweep, negative controls, CPU outputs, task counts and formal audit'
