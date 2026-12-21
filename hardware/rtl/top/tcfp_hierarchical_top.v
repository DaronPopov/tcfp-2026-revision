module tcfp_hierarchical_top (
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
    input  wire signed [31:0] epsilon,
    input  wire [127:0] dec_weights,
    input  wire signed [31:0] dec_bias,
    output wire [383:0] state_stack_out,
    output wire signed [31:0] ext_out,
    output wire         convergence_flag,
    output wire         done
);
    wire [63:0] ext_vec_in;
    wire [127:0] operand_state;
    wire [127:0] final_state;

    type_adapter_arb2q16_2d u_type_adapter (
        .type_tag(type_tag),
        .raw_data_in(raw_data_in),
        .ext_vec_out(ext_vec_in)
    );

    projection_encoder_2d_to_4d u_encoder (
        .ext_vec_in(ext_vec_in),
        .enc_weights(enc_weights),
        .enc_biases(enc_biases),
        .state_proj(operand_state)
    );

    tcfp_top u_core (
        .clk(clk),
        .rst(rst),
        .start(start),
        .state_in(operand_state),
        .epsilon(epsilon),
        .state_out(final_state),
        .convergence_flag(convergence_flag),
        .done(done)
    );

    projection_decoder_4d_to_1d u_decoder (
        .state_in(final_state),
        .dec_weights(dec_weights),
        .dec_bias(dec_bias),
        .ext_out(ext_out)
    );

    state_stack_384_pack u_stack_pack (
        .type_tag(type_tag),
        .adapter_id(adapter_id),
        .flags(flags),
        .sample_id(sample_id),
        .sequence_id(sequence_id),
        .operand_state(operand_state),
        .final_state(final_state),
        .state_stack(state_stack_out)
    );
endmodule
