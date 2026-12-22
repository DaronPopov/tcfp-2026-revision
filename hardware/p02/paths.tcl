set_param general.maxThreads 2
open_checkpoint [lindex $argv 0]
report_clocks -file clocks.rpt
report_exceptions -file exceptions.rpt
report_clock_interaction -file interactions.rpt
report_disable_timing -file disabled.rpt
foreach kind {min max} {
 report_timing -delay_type $kind -max_paths 5 -from [all_registers] -to [all_registers] -file reg_$kind.rpt
 report_timing -delay_type $kind -max_paths 4 -from [all_inputs] -file in_$kind.rpt
 report_timing -delay_type $kind -max_paths 4 -to [all_outputs] -file out_$kind.rpt
}
foreach name {pending x_reg run_reg bias_reg ticks_reg response epoch rule} {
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
