set -eu
v=/opt/2025.2/Vivado/data/verilog/src
iverilog -g2012 -DNET -s glbl -s tb -Ptb.N="$2" -y "$v/${LIB:-xeclib}" -o "$1/pilot" "$v/glbl.v" "$1/net.v" hardware/p01/test.sv
timeout 180 vvp "$1/pilot" +data="$3/v$2"
