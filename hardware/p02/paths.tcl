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
