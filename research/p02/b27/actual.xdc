create_clock -period 11.765 -name sys [get_ports clk]
set _xlnx_shared_i0 [get_ports -filter {DIRECTION == IN && NAME != clk}]
set_input_delay -clock sys -clock_fall -min 0.000 $_xlnx_shared_i0
set _xlnx_shared_i1 [all_outputs]
set_output_delay -clock sys -clock_fall -min 0.000 $_xlnx_shared_i1
set_input_delay -clock sys -clock_fall -max 1.000 $_xlnx_shared_i0
set_output_delay -clock sys -clock_fall -max 1.000 $_xlnx_shared_i1
