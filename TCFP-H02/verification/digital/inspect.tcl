set_param general.maxThreads 2
open_checkpoint signed.dcp
foreach c [get_cells -hierarchical -filter {NAME =~ *timer* && (NAME =~ *epoch* || NAME =~ *resetting*) && IS_SEQUENTIAL}] {
 puts "OBS $c [get_property REF_NAME $c] [get_property INIT $c] [get_nets -of_objects [get_pins $c/CE]]"
}
