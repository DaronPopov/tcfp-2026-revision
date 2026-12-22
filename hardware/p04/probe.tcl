set_param general.maxThreads 2
open_checkpoint [lindex $argv 0]
set_operating_conditions -junction_temp 25 -process typical
read_saif -strip_path tb/dut -out_file failed named.saif
report_power -file power.rpt
report_power -format xml -file power.xml
report_switching_activity -file switching [get_nets -hier]
