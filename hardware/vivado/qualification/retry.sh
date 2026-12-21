set -euo pipefail
root=$PWD
cd "$1"
export PATH=/opt/2025.2/Vivado/bin:/usr/bin
unset DISPLAY WAYLAND_DISPLAY
export CUDA_VISIBLE_DEVICES="" OMP_NUM_THREADS=1
/usr/bin/time -v timeout -k 10 1200 xelab --O0 --stats -mt 2 serial06 glbl -L unisims_ver -L secureip -s synth2
/usr/bin/time -v timeout -k 10 300 xsim synth2 -tclbatch "$root/vivado/progress.tcl" |tee synth2.out
grep -F 'SERIAL PASS 792' synth2.out
