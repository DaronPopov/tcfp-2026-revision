set -eu
export PATH=$HOME/.cache/ner06/lean-4.19.0-linux/bin:/usr/bin:$HOME/oss-cad-suite/bin:$PATH
uname -srmo
grep '^PRETTY_NAME=' /etc/os-release
python3 --version
python3 -c "import numpy;print('NumPy',numpy.__version__)"
git --version
lean --version
lake --version
yosys -V
verilator --version
iverilog -V 2>&1 | head -1
vvp -V 2>&1 | head -1
(
 export PATH=$HOME/oss-cad-suite/bin:$PATH
 iverilog -V 2>&1 | head -1
 vvp -V 2>&1 | head -1
 printf 'cocotb '
 cocotb-config --version
)
g++ --version | head -1
lscpu |grep -E '^Model name:|^Architecture:|^CPU\(s\):'
/opt/2025.2/Vivado/bin/vivado -version | head -4
pdftoppm -v 2>&1|head -1
pdftotext -v 2>&1|head -1
