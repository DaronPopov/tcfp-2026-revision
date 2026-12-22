set -eu
d=$1
v=/opt/2025.2/Vivado/data/verilog/src
for cell in FDRE CARRY4 LUT1 LUT2 LUT3 LUT4 LUT5 LUT6; do
  iverilog -g2012 -DNET -s tb -s glbl -y "$v/unisims" -o "$d/iso" "$v/glbl.v" "$v/xeclib/$cell.v" "$2/net.v" hardware/p01/test.sv
  if vvp "$d/iso" +data="$d/v2" >"$d/run";then echo "$cell pass";else echo "$cell $(grep 'FATAL' "$d/run")";fi
done
for l in unisims xeclib; do
  iverilog -g2012 -s test_lut -o "$d/lut" hardware/p02/lut.sv "$v/$l/LUT4.v"
  echo "$l"; vvp "$d/lut"
done
