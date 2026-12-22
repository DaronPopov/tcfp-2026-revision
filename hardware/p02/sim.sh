set -eu
d=$1
a=hardware/p02
python3 hardware/p01/model.py "$d"
mkdir -p "$d/F"
python3 "$a/fixed.py" "$d/F"
for b in B1 B2 FIXED;do
 case $b in B1) p=hardware/p01;; B2) p=$a;; FIXED) p=$d/F;; esac
 for n in 2 7;do
   iverilog -g2012 -D$b -s tb -Ptb.N=$n -o "$d/sim" "$p/tile.sv" "$p/core.sv" "$a/shell.sv" "$a/test.sv"
   vvp "$d/sim" +data="$d/v$n" >"$d/$b$n.log"
   grep PASS "$d/$b$n.log"
 done
done
