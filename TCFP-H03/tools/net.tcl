set_param general.maxThreads 2
open_checkpoint signed.dcp
set t [get_cells u_cmd/timer]
if {[llength $t]!=1} {error "No timer hierarchy"}
puts "ports [get_pins -of_objects $t]"
write_verilog -mode funcsim -cell u_cmd/timer timer.v
