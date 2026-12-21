set -eu
cd emulator
for k in 0 1 2 3 4 5;do
 d=../build/all$1-$k
 mkdir "$d"
 python3 ../mapping/mapped.py "$d" ../build/opt/tcfp "$k" >"$d/results.csv"
done
