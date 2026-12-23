set -euo pipefail
export PATH=$HOME/oss-cad-suite/bin:/usr/bin:$PATH
export PYTHONPATH="$PWD/formal/g01:$PWD/hardware/g01" COCOTB_RANDOM_SEED=303
root=$(realpath "$1")
shift
mkdir -p "$root/pins"
for key;do
 export PROFILE=$root/profiles/$key
 for alg in event early;do
  w=$root/pins/$key$alg
  mkdir "$w"
  def=''
  if [[ $alg == early ]];then def=-DFIX;fi
  (cd "$w";COMPILE_ARGS="$def" timeout 600 make -f "$(cocotb-config --makefiles)/Makefile.sim" SIM=icarus \
    VERILOG_SOURCES="$PROFILE/core.sv $PROFILE/live.sv" VERILOG_INCLUDE_DIRS="$PROFILE" \
    COCOTB_TOPLEVEL=g01_live COCOTB_TEST_MODULES=directed >log 2>&1)
  grep "PASS $key" "$w/log"
 done
done
