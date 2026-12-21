module q16_16_sine_lut (
    input  wire [7:0] phase,
    output reg  signed [31:0] sin_q16
);
    // 16-point cycle from phase[7:4], Q16.16 scale.
    always @* begin
        case (phase[7:4])
            4'h0: sin_q16 = 32'sh00000000; //  0.000000
            4'h1: sin_q16 = 32'sh000061f8; //  0.382683
            4'h2: sin_q16 = 32'sh0000b505; //  0.707107
            4'h3: sin_q16 = 32'sh0000ec84; //  0.923880
            4'h4: sin_q16 = 32'sh00010000; //  1.000000
            4'h5: sin_q16 = 32'sh0000ec84; //  0.923880
            4'h6: sin_q16 = 32'sh0000b505; //  0.707107
            4'h7: sin_q16 = 32'sh000061f8; //  0.382683
            4'h8: sin_q16 = 32'sh00000000; //  0.000000
            4'h9: sin_q16 = -32'sh000061f8; // -0.382683
            4'ha: sin_q16 = -32'sh0000b505; // -0.707107
            4'hb: sin_q16 = -32'sh0000ec84; // -0.923880
            4'hc: sin_q16 = -32'sh00010000; // -1.000000
            4'hd: sin_q16 = -32'sh0000ec84; // -0.923880
            4'he: sin_q16 = -32'sh0000b505; // -0.707107
            default: sin_q16 = -32'sh000061f8; // -0.382683
        endcase
    end
endmodule
