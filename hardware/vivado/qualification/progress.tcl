# Report simulation time even if a resource deadline interrupts a long run.
foreach interval {1ns 1us 10us 100us 1ms} {
    run $interval
    puts "Netlist progress [current_time] at [clock seconds]"
    flush stdout
}
run all
quit
