# P03 constraints and route audit reused for G01
set_param general.maxThreads 2
lassign $argv n variant period
set part [dict get {2 xc7a35tcpg236-1 7 xc7a200tfbg484-1} $n]
set src [file dirname [info script]]
set top g01_live
set defs [list G01]
if {$variant eq "early"} {lappend defs FIX} elseif {$variant ne "event"} {error "invalid variant"}
read_verilog -sv [list core.sv live.sv]
synth_design -mode out_of_context -top $top -part $part -generic N=$n -verilog_define $defs -flatten_hierarchy rebuilt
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
report_control_sets -verbose -file sets.rpt
report_clocks -file clocks.rpt
report_exceptions -file exceptions.rpt
report_clock_interaction -file interactions.rpt
report_disable_timing -file disabled.rpt
foreach kind {min max} {
 report_timing -delay_type $kind -max_paths 5 -from [all_registers] -to [all_registers] -file reg_$kind.rpt
 report_timing -delay_type $kind -max_paths 4 -from [all_inputs] -file in_$kind.rpt
 report_timing -delay_type $kind -max_paths 4 -to [all_outputs] -file out_$kind.rpt
}
foreach name {frame previous release_q trip exposed delta occupied start launch move_reg pending x_reg run_reg bias_reg ticks_reg response epoch rule} {
 set cells [get_cells -quiet -hier -filter "IS_SEQUENTIAL && NAME =~ *$name*"]
 if {[llength $cells]} {report_timing -to $cells -max_paths 3 -file $name.rpt}
}
set f [open io.txt w]
foreach dir {in out} {
 if {$dir eq "in"} {set ports [get_ports -filter {DIRECTION == IN && NAME != clk}]} else {set ports [all_outputs]}
 foreach dt {min max} {
   if {$dir eq "in"} {
     set paths [get_timing_paths -from $ports -delay_type $dt -max_paths 50000 -nworst 500]
   } else {
     set paths [get_timing_paths -to $ports -delay_type $dt -max_paths 50000]
   }
   set unique [lsort -unique [get_property [expr {$dir eq "in" ? "STARTPOINT_PIN" : "ENDPOINT_PIN"}] $paths]]
   puts $f "$dir $dt ports [llength $ports] covered [llength $unique] slack [get_property SLACK [lindex $paths 0]]"
 }
}
close $f
write_xdc -force actual.xdc
# Sorted lists can be crowded out by a reset tree. Re-query omitted starts.
set f [open starts.txt w]
foreach dt {max min} {
 set left [get_ports -filter {DIRECTION == IN && NAME != clk}]
 set total [llength $left]
 for {set j 0} {$j<20 && [llength $left]>0} {incr j} {
   set ps [get_timing_paths -quiet -delay_type $dt -from $left -max_paths 35000 -nworst 2]
   if {![llength $ps]} break
   foreach s [get_property STARTPOINT_PIN $ps] {set seen($dt,$s) 1}
   set remaining {}
   foreach s $left {if {![info exists seen($dt,$s)]} {lappend remaining $s}}
   set left $remaining
 }
 puts $f "$dt $total inputs missing [llength $left]"
}
close $f
set pend [get_cells -quiet -hier -filter {IS_SEQUENTIAL && NAME =~ *pending*}]
if {[llength $pend]} {report_timing -delay_type max -from [all_registers] -to $pend -max_paths 5 -file pending_reg.rpt}

report_design_analysis -congestion -file congestion.rpt
set f [open placement.tsv w]
foreach c [get_cells -hier -filter {IS_PRIMITIVE}] {
 puts $f "$c	[get_property REF_NAME $c]	[get_property LOC $c]	[get_property BEL $c]"
}
close $f
set f [open routing.tsv w]
foreach net [get_nets -hier] {
 puts $f "$net	[llength [get_pips -quiet -of_objects $net]]	[llength [get_nodes -quiet -of_objects $net]]"
}
close $f
