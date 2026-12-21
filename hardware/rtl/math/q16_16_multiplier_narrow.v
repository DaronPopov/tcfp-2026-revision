// Signed arithmetic floor to 1/16, retain all integer bits.
// The 40-bit product has eight fractional bits. Restore sixteen on output.
`default_nettype none
module q16_16_multiplier_narrow (
    input wire clk,
    input wire signed [31:0] a, b,
    output wire signed [31:0] y
);
    wire signed [19:0] qa = a[31:12];
    wire signed [19:0] qb = b[31:12];
    reg signed [39:0] product;
    always @(posedge clk)
        product <= qa * qb;
    wire overflow = product[39:23] != {17{product[39]}};
    assign y = overflow ? (product[39] ? 32'sh80000000 : 32'sh7fffffff)
                        : {product[23:0],8'b0};
endmodule
`default_nettype wire
