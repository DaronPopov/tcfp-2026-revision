set_param general.maxThreads 2
open_checkpoint routed.dcp
report_timing -from [all_registers] -to [all_registers] -delay_type min_max -file internal.rpt
