module projection_row_2d (
    input  wire signed [31:0] x0,
    input  wire signed [31:0] x1,
    input  wire signed [31:0] w0,
    input  wire signed [31:0] w1,
    input  wire signed [31:0] bias,
    output wire signed [31:0] y
);
    wire signed [31:0] p0;
    wire signed [31:0] p1;
    wire signed [31:0] sum;

    q16_16_multiplier u_mul_0 (
        .a(w0),
        .b(x0),
        .y(p0)
    );

    q16_16_multiplier u_mul_1 (
        .a(w1),
        .b(x1),
        .y(p1)
    );

    q16_16_adder u_add_0 (
        .a(p0),
        .b(p1),
        .y(sum)
    );

    q16_16_adder u_add_1 (
        .a(sum),
        .b(bias),
        .y(y)
    );
endmodule
