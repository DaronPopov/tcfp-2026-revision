# One bounded physical optimization of the original placed and routed design.
# Preserve constraints for the first retest. Use fallback only on setup failure.
set_param general.maxThreads 2
open_checkpoint [lindex $argv 0]
set period [lindex $argv 1]
if {[catch {phys_opt_design -directive AggressiveExplore} reason]} {puts "Optimization unavailable $reason"}
route_design -preserve
report_timing_summary -delay_type min_max -report_unconstrained -file retry.rpt
write_checkpoint -force retry.dcp
if {[get_property SLACK [get_timing_paths -delay_type max -max_paths 1]] < 0} {
create_clock -name sys -period $period [get_ports clk]
set ins [get_ports -filter {DIRECTION == IN && NAME != clk}]
foreach {type delay} {-min 0 -max 1} {
 set_input_delay -clock sys -clock_fall $type $delay $ins
 set_output_delay -clock sys -clock_fall $type $delay [all_outputs]
}
route_design -preserve
}
write_checkpoint -force routed.dcp
report_timing_summary -delay_type min_max -report_unconstrained -file timing.rpt
report_route_status -file route.rpt
report_drc -file drc.rpt
report_methodology -file method.rpt
report_cdc -file cdc.rpt
report_utilization -file util.rpt
report_high_fanout_nets -file fanout.rpt
write_verilog -mode funcsim -force net.v
write_verilog -mode timesim -sdf_anno true -force timed.v
write_sdf -force timed.sdf
