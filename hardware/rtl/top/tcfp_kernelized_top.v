module tcfp_kernelized_top (
    input  wire         clk,
    input  wire         rst,
    input  wire         start,
    input  wire [63:0]  raw_data_in,
    input  wire [7:0]   type_tag,
    input  wire [7:0]   adapter_id,
    input  wire [7:0]   flags,
    input  wire [31:0]  sample_id,
    input  wire [31:0]  sequence_id,
    input  wire [255:0] enc_weights,
    input  wire [127:0] enc_biases,
    input  wire [31:0]  kernel_ctrl_word,
    input  wire signed [31:0] epsilon,
    input  wire [127:0] dec_weights,
    input  wire signed [31:0] dec_bias,
    output wire [383:0] state_stack_out,
    output wire signed [31:0] ext_out,
    output wire         convergence_flag,
    output wire         busy,
    output wire         done
);
    wire [2:0] opcode;
    wire       micro_mode;
    wire [1:0] src_a_sel;
    wire [1:0] src_b_sel;
    wire [1:0] dst_sel;
    wire [7:0] iterations;
    wire       sine_enable;
    wire signed [31:0] sine_amp;
    wire [7:0] sine_phase_step;
    wire signed [31:0] sine_den_min;

    kernel_ctrl_decode u_ctrl_decode (
        .ctrl_word(kernel_ctrl_word),
        .opcode(opcode),
        .micro_mode(micro_mode),
        .src_a_sel(src_a_sel),
        .src_b_sel(src_b_sel),
        .dst_sel(dst_sel),
        .iterations(iterations),
        .sine_enable(sine_enable),
        .sine_amp(sine_amp),
        .sine_phase_step(sine_phase_step),
        .sine_den_min(sine_den_min)
    );

    tcfp_iterative_hierarchical_top u_iterative_top (
        .clk(clk),
        .rst(rst),
        .start(start),
        .raw_data_in(raw_data_in),
        .type_tag(type_tag),
        .adapter_id(adapter_id),
        .flags(flags),
        .sample_id(sample_id),
        .sequence_id(sequence_id),
        .enc_weights(enc_weights),
        .enc_biases(enc_biases),
        .opcode(opcode),
        .iterations(iterations),
        .micro_mode(micro_mode),
        .src_a_sel(src_a_sel),
        .src_b_sel(src_b_sel),
        .dst_sel(dst_sel),
        .sine_enable(sine_enable),
        .sine_amp(sine_amp),
        .sine_phase_step(sine_phase_step),
        .sine_den_min(sine_den_min),
        .epsilon(epsilon),
        .dec_weights(dec_weights),
        .dec_bias(dec_bias),
        .state_stack_out(state_stack_out),
        .ext_out(ext_out),
        .convergence_flag(convergence_flag),
        .busy(busy),
        .done(done)
    );
endmodule
