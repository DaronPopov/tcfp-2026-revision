set repo_dir [file normalize [file join [file dirname [info script]] ".."]]
set build_dir [file join $repo_dir build]
file mkdir $build_dir

set part_name "xc7a200tfbg484-1"
set top_name "tcfp_a200t_top"

create_project -in_memory -part $part_name
set_property target_language Verilog [current_project]
set_property default_lib xil_defaultlib [current_project]

read_verilog -library xil_defaultlib [list \
    [file join $repo_dir rtl math q16_16_multiplier.v] \
    [file join $repo_dir rtl math q16_16_divider.v] \
    [file join $repo_dir rtl core tcfp_div_wave_mux.v] \
    [file join $repo_dir rtl core toroidal_loop.v] \
    [file join $repo_dir rtl core tcfp_opcode_alu.v] \
    [file join $repo_dir rtl control tcfp_wave_tlsf_controller.v] \
    [file join $repo_dir rtl memory tlsf_state_slot_allocator.v] \
    [file join $repo_dir rtl state_space layout kernel_ctrl_decode.v] \
    [file join $repo_dir rtl state_space layout state_stack_384_pack.v] \
    [file join $repo_dir rtl boundary encode projection_encoder_2d_to_4d.v] \
    [file join $repo_dir rtl boundary encode projection_row_2d.v] \
    [file join $repo_dir rtl boundary decode projection_decoder_4d_to_1d.v] \
    [file join $repo_dir rtl boundary decode projection_row_4d.v] \
    [file join $repo_dir rtl boundary adapters type_adapter_arb2q16_2d.v] \
    [file join $repo_dir rtl top tcfp_projected_top.v] \
    [file join $repo_dir rtl top tcfp_wave_managed_programmed_top.v] \
    [file join $repo_dir rtl top tcfp_kernelized_top.v] \
    [file join $repo_dir rtl top tcfp_top.v] \
    [file join $repo_dir rtl top tcfp_iterative_hierarchical_top.v] \
    [file join $repo_dir rtl top tcfp_basys3_top.v] \
    [file join $repo_dir rtl top tcfp_programmed_top.v] \
    [file join $repo_dir rtl top tcfp_hierarchical_top.v] \
    [file join $repo_dir rtl top tcfp_k7_160t_top.v] \
    [file join $repo_dir rtl math q16_16_adder.v] \
    [file join $repo_dir rtl math q16_16_divider_pipe.v] \
    [file join $repo_dir rtl math q16_16_multiplier_narrow.v] \
    [file join $repo_dir rtl math q16_16_multiplier_pipe.v] \
    [file join $repo_dir rtl math q16_16_sine_lut.v] \
    [file join $repo_dir rtl math q16_16_tanh_lut.v] \
    [file join $repo_dir rtl io tcfp_cmd_interface.v] \
    [file join $repo_dir rtl core tcfp_core_tile.v] \
    [file join $repo_dir rtl core tcfp_coupling_unit.v] \
    [file join $repo_dir rtl core tcfp_iterative_core.v] \
    [file join $repo_dir rtl top tcfp_toroidal_array.v] \
    [file join $repo_dir rtl io uart_rx.v] \
    [file join $repo_dir rtl io uart_tx.v] \
    [file join $repo_dir rtl top tcfp_a200t_top.v] \
]

read_xdc [file join $repo_dir tcfp_a200t_top.xdc]

synth_design -top $top_name -part $part_name
write_checkpoint -force [file join $build_dir post_synth.dcp]
report_utilization -file [file join $build_dir utilization_post_synth.rpt]
report_timing_summary -file [file join $build_dir timing_post_synth.rpt]

report_utilization -hierarchical -file build/hierarchy.rpt
opt_design
place_design
write_checkpoint -force build/post_place.dcp
report_utilization -file build/placed.rpt
report_timing_summary -file build/placed_time.rpt
phys_opt_design
route_design
phys_opt_design

write_checkpoint -force [file join $build_dir post_route.dcp]
report_utilization -file [file join $build_dir utilization.rpt]
report_timing_summary -file [file join $build_dir timing_summary.rpt]

report_route_status -file build/routes.rpt
report_control_sets -file build/control.rpt
report_drc -file build/drc.rpt
report_methodology -file build/method.rpt
check_timing -verbose -file build/check.rpt
exit
