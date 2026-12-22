set_param general.maxThreads 2
lassign $argv n variant period
set part [dict get {2 xc7a35tcpg236-1 7 xc7a200tfbg484-1} $n]
set src [file dirname [info script]]
if {$variant eq "B1"} {
 read_verilog -sv [list $src/../p01/tile.sv $src/../p01/core.sv $src/shell.sv]
} else {
 read_verilog -sv [list $src/tile.sv $src/core.sv $src/shell.sv]
}
synth_design -mode out_of_context -top p02_shell -part $part -generic N=$n -verilog_define $variant -flatten_hierarchy [expr {$variant eq "B1" ? "rebuilt" : "none"}]
create_clock -name sys -period $period [get_ports clk]
set ins [get_ports -filter {DIRECTION == IN && NAME != clk}]
foreach {type delay} {-min 0 -max 1} {
 set_input_delay -clock sys -clock_fall $type $delay $ins
 set_output_delay -clock sys -clock_fall $type $delay [all_outputs]
}
report_timing_summary -file synth.rpt
write_verilog -mode funcsim -force synth.v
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
write_verilog -mode timesim -sdf_anno true -force timed.v
write_sdf -force timed.sdf
