// Pipelined Q16.16 saturating multiplier
//
// The raw 64-bit product is registered (one-cycle latency).
// Vivado maps the register to DSP48E1 PREG, breaking the
// combinational path between the DSP cascade and saturation logic.
//
// Timing: inputs sampled at cycle N, saturated output valid at cycle N+1.
module q16_16_multiplier_pipe (
    input  wire                clk,
    input  wire signed [31:0]  a,
    input  wire signed [31:0]  b,
    output reg  signed [31:0]  y
);
    // Combinational 32×32 → 64-bit signed multiply
    (* use_dsp = "yes" *) wire signed [63:0] product_full;
    assign product_full = a * b;

    // Register the raw product — Vivado infers DSP48E1 PREG
    reg signed [63:0] product_reg;
    always @(posedge clk)
        product_reg <= product_full;

    // Fast overflow detection from registered product.
    // After arithmetic right-shift by 16 the 32-bit result is
    // product_reg[47:16].  Overflow occurs when the sign extension
    // bits product_reg[63:47] are not all identical.
    wire overflow;
    assign overflow = (product_reg[63:47] != {17{product_reg[63]}});

    always @* begin
        if (overflow)
            y = product_reg[63] ? 32'sh80000000 : 32'sh7fffffff;
        else
            y = product_reg[47:16];
    end
endmodule
