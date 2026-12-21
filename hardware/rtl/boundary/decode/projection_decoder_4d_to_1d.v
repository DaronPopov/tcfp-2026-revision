module projection_decoder_4d_to_1d (
    input  wire [127:0] state_in,
    input  wire [127:0] dec_weights,
    input  wire signed [31:0] dec_bias,
    output wire signed [31:0] ext_out
);
    wire signed [31:0] s0;
    wire signed [31:0] s1;
    wire signed [31:0] s2;
    wire signed [31:0] s3;
    wire signed [31:0] w0;
    wire signed [31:0] w1;
    wire signed [31:0] w2;
    wire signed [31:0] w3;

    assign s0 = state_in[31:0];
    assign s1 = state_in[63:32];
    assign s2 = state_in[95:64];
    assign s3 = state_in[127:96];

    assign w0 = dec_weights[31:0];
    assign w1 = dec_weights[63:32];
    assign w2 = dec_weights[95:64];
    assign w3 = dec_weights[127:96];

    projection_row_4d u_decode (
        .s0(s0),
        .s1(s1),
        .s2(s2),
        .s3(s3),
        .w0(w0),
        .w1(w1),
        .w2(w2),
        .w3(w3),
        .bias(dec_bias),
        .y(ext_out)
    );
endmodule
