set_param general.maxThreads 2
set base [file normalize [file join [file dirname [info script]] ..]]
set n [lindex $argv 0]
create_project -in_memory -part xc7a35tcpg236-1
set f [open $base/sources]
foreach path [split [string trim [read $f]] \n] {read_verilog $path}
close $f
read_xdc $base/board-constraints.xdc
synth_design -top h01 -part xc7a35tcpg236-1 -generic SIDE=$n
write_checkpoint synth.dcp
report_utilization -hierarchical -file hier.rpt
report_utilization -file synth.rpt
opt_design
place_design
write_checkpoint placed.dcp
route_design
write_checkpoint route.dcp
report_utilization -file final.rpt
report_route_status -file nets.rpt
report_clocks -file clocks.rpt
report_timing_summary -delay_type min_max -report_unconstrained -file timing.rpt
report_drc -file drc.rpt
report_methodology -file method.rpt
report_cdc -file cdc.rpt
report_clock_interaction -file interaction.rpt
report_exceptions -file exceptions.rpt
report_io -file io.rpt
check_timing -verbose -file check.rpt
puts "ROUTE_COMPLETE $n"
