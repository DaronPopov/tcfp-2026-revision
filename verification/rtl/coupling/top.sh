set -eu
source env.sh
dir=$(mktemp -d)
files=$(awk '/ rtl\// {print "../NER-04/"$2}' results/closure)
verilator --lint-only --top-module tcfp_a200t_top -Wno-fatal $files
verilator --cc --top-module tcfp_a200t_top --Mdir "$dir" -Wno-fatal $files
make -C "$dir" -f Vtcfp_a200t_top.mk -j3
