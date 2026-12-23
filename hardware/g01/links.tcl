# Additional offline STA. Keep the worst path per source and endpoint pin.
set_param general.maxThreads 2
source [file join [file dirname [info script]] .. p04 help.tcl]
foreach dir $argv {
 set name [file tail $dir]
 open_checkpoint $dir/routed.dcp
 file mkdir $name
 set f [open $name/paths.tsv w]
 puts $f "from\tto\tdelay\tlogic\tnet\tlevels\tslack"
 set state [get_cells -hier -filter {IS_SEQUENTIAL && NAME =~ */x_reg}]
 set targets [get_cells -hier -filter {IS_SEQUENTIAL && (NAME =~ */x_reg || NAME =~ */pending_reg)}]
 if {![llength $state]} {error "unresolved state"}
 set first 1
 foreach c $state {
  set paths [get_timing_paths -from $c -to $targets -delay_type max -max_paths 1000 -nworst 1]
  foreach path $paths {
    if {$first} {
      report_property -file $name/fields.txt $path
      set first 0
    }
    set fields {}
    foreach key {STARTPOINT_PIN ENDPOINT_PIN DATAPATH_DELAY DATAPATH_LOGIC_DELAY DATAPATH_NET_DELAY LOGIC_LEVELS SLACK} {
      if {[lsearch -exact [list_property $path] $key] == -1} {
       lappend fields NA
      } else {
       lappend fields [get_property $key $path]
      }
    }
    puts $f [join $fields "\t"]
  }
 }
 close $f
 set f [open $name/resources.txt w]
 foreach what {pips nodes} {
   set all [get_$what -quiet -of_objects [get_nets -hier]]
   puts $f "$what [llength [lsort -unique $all]]"
 }
 close $f
 close_design
}
