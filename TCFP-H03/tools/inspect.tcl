set_param general.maxThreads 2
open_checkpoint signed.dcp
foreach c [get_cells -hierarchical -filter {NAME =~ *timer* && (NAME =~ *epoch* || NAME =~ *admitted* || NAME =~ *exhausted* || NAME =~ *delay_count*) && IS_SEQUENTIAL}] {
 puts "OBS $c [get_property REF_NAME $c] [get_property INIT $c] [get_nets -of_objects [get_pins $c/CE]]"
}
set pin [get_pins u_cmd/timer/admitted_reg/D]
puts "ADMISSION [all_fanin -startpoints_only -flat -to $pin]"
puts "CONSUMERS [all_fanout -endpoints_only -flat -from [get_pins u_cmd/timer/admitted_reg/Q]]"
