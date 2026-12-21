run 75 us
foreach path {/boot/dut/locked /boot/dut/rst /boot/tx /boot/led /boot/button} {
 puts "$path [get_value $path]"
}
quit
