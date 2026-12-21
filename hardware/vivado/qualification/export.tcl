set_param general.maxThreads 1
open_checkpoint [lindex $argv 0]
if {[lindex $argv 1] eq "timing"} {
  write_verilog -mode timesim -sdf_anno false device.v
  write_sdf -process_corner slow slow.sdf
  write_sdf -process_corner fast fast.sdf
} else {
  write_verilog -mode funcsim device.v
}
exit
