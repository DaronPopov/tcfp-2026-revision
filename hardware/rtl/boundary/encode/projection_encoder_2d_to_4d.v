module projection_encoder_2d_to_4d (
    input  wire [63:0]  ext_vec_in,
    input  wire [255:0] enc_weights,
    input  wire [127:0] enc_biases,
    output wire [127:0] state_proj
);
    wire signed [31:0] x0;
    wire signed [31:0] x1;

    wire signed [31:0] w00;
    wire signed [31:0] w01;
    wire signed [31:0] w10;
    wire signed [31:0] w11;
    wire signed [31:0] w20;
    wire signed [31:0] w21;
    wire signed [31:0] w30;
    wire signed [31:0] w31;

    wire signed [31:0] b0;
    wire signed [31:0] b1;
    wire signed [31:0] b2;
    wire signed [31:0] b3;

    wire signed [31:0] s0;
    wire signed [31:0] s1;
    wire signed [31:0] s2;
    wire signed [31:0] s3;

    assign x0 = ext_vec_in[31:0];
    assign x1 = ext_vec_in[63:32];

    assign w00 = enc_weights[31:0];
    assign w01 = enc_weights[63:32];
    assign w10 = enc_weights[95:64];
    assign w11 = enc_weights[127:96];
    assign w20 = enc_weights[159:128];
    assign w21 = enc_weights[191:160];
    assign w30 = enc_weights[223:192];
    assign w31 = enc_weights[255:224];

    assign b0 = enc_biases[31:0];
    assign b1 = enc_biases[63:32];
    assign b2 = enc_biases[95:64];
    assign b3 = enc_biases[127:96];

    projection_row_2d u_row_0 (
        .x0(x0),
        .x1(x1),
        .w0(w00),
        .w1(w01),
        .bias(b0),
        .y(s0)
    );

    projection_row_2d u_row_1 (
        .x0(x0),
        .x1(x1),
        .w0(w10),
        .w1(w11),
        .bias(b1),
        .y(s1)
    );

    projection_row_2d u_row_2 (
        .x0(x0),
        .x1(x1),
        .w0(w20),
        .w1(w21),
        .bias(b2),
        .y(s2)
    );

    projection_row_2d u_row_3 (
        .x0(x0),
        .x1(x1),
        .w0(w30),
        .w1(w31),
        .bias(b3),
        .y(s3)
    );

    // Canonical TL state mapping:
    // s0 -> phase, s1 -> field, s2 -> coupling_accum, s3 -> bias
    assign state_proj[31:0] = s0;
    assign state_proj[63:32] = s1;
    assign state_proj[95:64] = s2;
    assign state_proj[127:96] = s3;
endmodule
