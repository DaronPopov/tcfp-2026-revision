set_param general.maxThreads 2
open_checkpoint signed.dcp
if {[get_property PART [current_design]] ne "xc7a35tcpg236-1"} {error "wrong part"}
foreach corner {min max} {
 set p [get_timing_paths -delay_type $corner -max_paths 1]
 if {[llength $p]!=1 || [get_property SLACK $p]<0} {error "negative slack"}
}
report_drc -ruledeck bitstream_checks -file bitcheck.rpt
foreach v [get_drc_violations -quiet] {
 if {[get_property SEVERITY $v] in {Error {Critical Warning}}} {error "blocking DRC $v"}
}
write_bitstream H01-2X2.bit
