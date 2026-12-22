set_param general.maxThreads 2
lassign $argv checkpoint traces kind
open_checkpoint $checkpoint
set_operating_conditions -process typical
proc measure {name} {
 report_power -file $name.rpt
 report_power -xpe $name.xpe
 report_switching_activity -file $name.switch [get_nets -hier]
}
if {$kind eq "net"} {
 set_operating_conditions -junction_temp 25
 measure default
 close_design
 open_checkpoint $checkpoint
 read_saif -strip_path tb/dut -out_file ambient.miss $traces/leaf311_run.mapped
 measure ambient
}
set_operating_conditions -junction_temp 25
if {$kind eq "net"} {
 reset_switching_activity [get_nets -hier]
 reset_switching_activity [get_ports]
 if {[catch {read_saif -strip_path INVALID/hierarchy -out_file wrong.miss $traces/leaf311_run.mapped} problem]} {puts "EXPECTED $problem"}
}
foreach row [split [string trim [read [open $traces/jobs]]] "\n"] {
 set key [lindex $row 0]
 if {$kind eq "repeat" && ![string match leaf*_run $key]} continue
 puts "WINDOW $key"
 read_saif -strip_path tb/dut -out_file $key.miss $traces/$key.mapped
 measure $key

 if {[string match leaf*_run $key] && $kind eq "net"} {
  set_operating_conditions -junction_temp 60
  measure hot$key
  set_operating_conditions -junction_temp 25
 }
}
