set -eu
cd emulator
for i in 1 2;do
 d=../build/directed$i
 mkdir $d
 python3 ../mapping/mapped.py "$d" ../build/opt/tcfp directed >"$d/results.csv"
done
cmp ../build/directed{1,2}/mapped.out
cp ../build/directed1/results.csv ../qualification/directed.csv
