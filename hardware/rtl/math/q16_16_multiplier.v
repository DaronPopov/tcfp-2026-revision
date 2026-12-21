module q16_16_multiplier #(
    parameter WRAP = 0
) (
    input  wire signed [31:0] a,
    input  wire signed [31:0] b,
    output reg  signed [31:0] y
);
    (* use_dsp = "yes" *) wire signed [63:0] product_full;
    assign product_full = a * b;

    // Fast overflow detection: after a 16-bit arithmetic right-shift the
    // 32-bit result lives in product_full[47:16].  Overflow occurs when
    // bits [63:47] are not all identical (sign extension mismatch).
    // This replaces the previous 64-bit magnitude comparisons which
    // synthesised to long carry chains on Xilinx 7-series.
    wire overflow;
    assign overflow = (product_full[63:47] != {17{product_full[63]}});

    always @* begin
        if (WRAP != 0) begin
            y = product_full[47:16];
        end else if (overflow) begin
            y = product_full[63] ? 32'sh80000000 : 32'sh7fffffff;
        end else begin
            y = product_full[47:16];
        end
    end
endmodule
