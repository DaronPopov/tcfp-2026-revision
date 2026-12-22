set_param general.maxThreads 2
set n [lindex $argv 0]
set part [dict get {2 xc7a35tcpg236-1 7 xc7a200tfbg484-1} $n]
set period [dict get {2 20.000 7 11.765} $n]
set src [file dirname [info script]]
read_verilog -sv [list $src/tile.sv $src/core.sv]
synth_design -mode out_of_context -top p01_core -part $part -generic N=$n
create_clock -name sys -period $period [get_ports clk]
set ins [get_ports -filter {DIRECTION == IN && NAME != clk}]
set_input_delay -clock sys -max 1 $ins
set_input_delay -clock sys -min 0 $ins
set_output_delay -clock sys -max 1 [all_outputs]
set_output_delay -clock sys -min 0 [all_outputs]
opt_design
place_design
route_design
write_checkpoint -force routed.dcp
report_route_status -file route.rpt
report_utilization -file util.rpt
report_timing_summary -delay_type min_max -report_unconstrained -file timing.rpt
report_drc -file drc.rpt
report_methodology -file method.rpt
report_cdc -file cdc.rpt
report_clock_utilization -file clock.rpt
report_high_fanout_nets -file fanout.rpt
write_verilog -mode funcsim -force net.v
