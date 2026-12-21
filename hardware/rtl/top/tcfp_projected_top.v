module tcfp_projected_top (
    input  wire         clk,
    input  wire         rst,
    input  wire         start,
    input  wire [63:0]  ext_vec_in,
    input  wire [255:0] enc_weights,
    input  wire [127:0] enc_biases,
    input  wire signed [31:0] epsilon,
    input  wire [127:0] dec_weights,
    input  wire signed [31:0] dec_bias,
    output wire [127:0] state_out,
    output wire signed [31:0] ext_out,
    output wire         convergence_flag,
    output wire         done
);
    wire [127:0] state_proj;

    projection_encoder_2d_to_4d u_encoder (
        .ext_vec_in(ext_vec_in),
        .enc_weights(enc_weights),
        .enc_biases(enc_biases),
        .state_proj(state_proj)
    );

    tcfp_top u_core (
        .clk(clk),
        .rst(rst),
        .start(start),
        .state_in(state_proj),
        .epsilon(epsilon),
        .state_out(state_out),
        .convergence_flag(convergence_flag),
        .done(done)
    );

    projection_decoder_4d_to_1d u_decoder (
        .state_in(state_out),
        .dec_weights(dec_weights),
        .dec_bias(dec_bias),
        .ext_out(ext_out)
    );
endmodule
