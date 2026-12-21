module kernel_ctrl_decode (
    input  wire [31:0] ctrl_word,
    output wire [2:0]  opcode,
    output wire        micro_mode,
    output wire [1:0]  src_a_sel,
    output wire [1:0]  src_b_sel,
    output wire [1:0]  dst_sel,
    output wire [7:0]  iterations,
    output wire        sine_enable,
    output wire signed [31:0] sine_amp,
    output wire [7:0]  sine_phase_step,
    output wire signed [31:0] sine_den_min
);
    localparam signed [31:0] C_0P25 = 32'sh00004000;
    localparam signed [31:0] C_0P5 = 32'sh00008000;

    // Control word layout:
    // [2:0]   opcode
    // [3]     micro_mode
    // [5:4]   src_a_sel
    // [7:6]   src_b_sel
    // [9:8]   dst_sel
    // [17:10] iterations
    // [18]    sine_enable
    // [22:19] sine_amp_code (amp = code * 1/32)
    // [30:23] sine_phase_step
    // [31]    sine_den_min_mode (0 -> 0.25, 1 -> 0.5)
    assign opcode = ctrl_word[2:0];
    assign micro_mode = ctrl_word[3];
    assign src_a_sel = ctrl_word[5:4];
    assign src_b_sel = ctrl_word[7:6];
    assign dst_sel = ctrl_word[9:8];
    assign iterations = ctrl_word[17:10];
    assign sine_enable = ctrl_word[18];
    assign sine_amp = {17'd0, ctrl_word[22:19], 11'd0};
    assign sine_phase_step = ctrl_word[30:23];
    assign sine_den_min = ctrl_word[31] ? C_0P5 : C_0P25;
endmodule
