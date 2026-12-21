set -e
cd emulator
for mode in tools ../mapping;do
 d=../build/pack$(basename $mode)$1
 mkdir $d
 python3 $mode/mapped.py $d ../build/opt/tcfp >$d/results.csv
done
