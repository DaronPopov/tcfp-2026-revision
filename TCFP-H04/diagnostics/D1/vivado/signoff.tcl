set_param general.maxThreads 2
open_checkpoint route.dcp
set_min_delay 0.0 -to [get_ports {led uart_txd}]
report_timing_summary -delay_type min_max -report_unconstrained -file signed.rpt
report_exceptions -file boundaries.rpt
report_timing -delay_type min -to [get_ports {led uart_txd}] -max_paths 2 -file outputs.rpt
report_timing -delay_type max -to [get_ports {led uart_txd}] -max_paths 2 -file outputs_max.rpt
check_timing -verbose -file signed_check.rpt
write_checkpoint signed.dcp
report_timing -delay_type min -max_paths 25 -file hold25.rpt
report_timing -delay_type min -from [get_cells -hier -filter {NAME =~ *timer* && IS_SEQUENTIAL}] -max_paths 5 -file monitor_min.rpt
report_timing -delay_type max -from [get_cells -hier -filter {NAME =~ *timer* && IS_SEQUENTIAL}] -max_paths 5 -file monitor_max.rpt
foreach c [get_cells -hier -filter {NAME =~ *timer*epoch* && IS_SEQUENTIAL}] {puts "INITCHECK $c [get_property INIT $c]"}
