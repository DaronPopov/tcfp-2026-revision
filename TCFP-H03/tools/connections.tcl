set_param general.maxThreads 2
open_checkpoint signed.dcp
foreach pin {p_0_in rst clk admitted_reg_0} {
 set target [get_pins u_cmd/timer/$pin]
 puts "ORIGIN $pin [get_nets -segments -of_objects $target] [all_fanin -startpoints_only -flat -to $target]"
}
