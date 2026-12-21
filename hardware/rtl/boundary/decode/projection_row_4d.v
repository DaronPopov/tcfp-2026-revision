module projection_row_4d (
    input  wire signed [31:0] s0,
    input  wire signed [31:0] s1,
    input  wire signed [31:0] s2,
    input  wire signed [31:0] s3,
    input  wire signed [31:0] w0,
    input  wire signed [31:0] w1,
    input  wire signed [31:0] w2,
    input  wire signed [31:0] w3,
    input  wire signed [31:0] bias,
    output wire signed [31:0] y
);
    wire signed [31:0] p0;
    wire signed [31:0] p1;
    wire signed [31:0] p2;
    wire signed [31:0] p3;
    wire signed [31:0] sum01;
    wire signed [31:0] sum23;
    wire signed [31:0] sum_all;

    q16_16_multiplier u_mul_0 (
        .a(w0),
        .b(s0),
        .y(p0)
    );

    q16_16_multiplier u_mul_1 (
        .a(w1),
        .b(s1),
        .y(p1)
    );

    q16_16_multiplier u_mul_2 (
        .a(w2),
        .b(s2),
        .y(p2)
    );

    q16_16_multiplier u_mul_3 (
        .a(w3),
        .b(s3),
        .y(p3)
    );

    q16_16_adder u_add_0 (
        .a(p0),
        .b(p1),
        .y(sum01)
    );

    q16_16_adder u_add_1 (
        .a(p2),
        .b(p3),
        .y(sum23)
    );

    q16_16_adder u_add_2 (
        .a(sum01),
        .b(sum23),
        .y(sum_all)
    );

    q16_16_adder u_add_3 (
        .a(sum_all),
        .b(bias),
        .y(y)
    );
endmodule
