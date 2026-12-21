set -eu
here=$PWD
rtl=$PWD/../NER-04/rtl
emu=$PWD/../NER-04/emulator
dir=$(mktemp -d)
echo "$dir"
cd "$dir"
python3 "$here/tests/generate.py"
g++ -O2 -std=c++20 -I"$emu/include" "$here/tests/reference.cpp" "$emu/src/model.cpp" -o ref
./ref <ops >cpp
cmp cpp ret
set -- "$here/tests/tb.sv" "$rtl/core/tcfp_coupling_unit.v" "$rtl/math/q16_16_adder.v" "$rtl/math/q16_16_multiplier_pipe.v"
iverilog -g2012 -s tb -o sim "$@"
vvp sim >iv
grep '^[0-9]' iv >sample
cmp sample expected
"$HOME/oss-cad-suite/bin/verilator" --binary -j 3 --timing --top tb -Wno-fatal "$@"
obj_dir/Vtb >vl
grep '^[0-9]' vl >sample
cmp sample expected
lean --run "$here/TCFPFormal/Machine.lean" inputs >model
cmp model expected
sha256sum inputs expected model sample ret cpp
head -35 inputs >"$here/fixtures/input.txt"
head -35 expected >"$here/fixtures/output.txt"
mkdir seq
cd seq
python3 "$here/tests/sequences.py"
vvp ../sim >iv
../obj_dir/Vtb >vl
for t in iv vl; do grep '^[0-9]' "$t" >sample; cmp sample expected; done
lean --run "$here/TCFPFormal/Machine.lean" inputs >model
cmp model expected
sha256sum inputs expected model sample
