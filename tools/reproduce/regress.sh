source tools/reproduce/env.sh
d=$(mktemp -d "$W/replay.XXXXXX")
echo "$d"
mkdir -p "$d"/{NER-04,NER-05/fixtures,NER-05/results,NER-06}
cp -r software/{emulator,mapping} hardware/rtl "$OLD/NER-04/baseline" "$d/NER-04"
cp -r algorithms/numerical "$d/NER-04/research"
cp -r verification/regressions/legacy "$d/NER-05/experiments"
cp -r algorithms/programs/current "$d/NER-06/fixtures"
cp -r verification/differential/prefix "$d/NER-06/tests"
mkdir "$d/NER-06/results"
cp "$OLD"/NER-06/results/{algvl.csv,events.gz,words,lean.in,execute.log} "$d/NER-06/results"
git -C "$OLD/NER-03" archive HEAD | tar -x -C "$d" --one-top-level=NER-03
cd "$d"
for pass in 04 03;do
 (cd NER-$pass
 src=emulator;tools=mapping;result=research/evaluation
 if [[ $pass = 03 ]];then src=.;tools=tools;result=qualification;fi
 cmake -S "$src" -B build/r01 -DCMAKE_BUILD_TYPE=Release
 cmake --build build/r01 --parallel 1
 ctest --test-dir build/r01 --output-on-failure
 python3 "$tools/study.py" build/r01/tcfp build/new
 cmp build/new/convergence-results.csv "$OLD/NER-$pass/$result/convergence-results.csv"
 sha256sum build/new/convergence-results.csv "$OLD/NER-$pass/$result/convergence-results.csv")
done
(cd NER-05
 python3 experiments/grid.py "$d/NER-04/build/r01/tcfp"
 for f in fixtures/*.hex;do cmp "$f" "$R/algorithms/programs/legacy/${f##*/}";done
 python3 "$R/tools/reproduce/grid.py" "$OLD" "$d")
(cd NER-06; python3 tests/recover_cli.py "$d/NER-04/build/r01/tcfp")
echo 'PASS CTest, CSV, grid, contraction, prefix and retained event comparison'
cd "$R"; bash tools/reproduce/studies.sh "$d/NER-04/build/r01/tcfp"
