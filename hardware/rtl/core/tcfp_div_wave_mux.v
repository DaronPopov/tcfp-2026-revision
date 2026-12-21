module tcfp_div_wave_mux (
    input  wire [7:0]         type_tag,
    input  wire [2:0]         opcode,
    input  wire signed [31:0] field_in,
    input  wire               sine_enable,
    input  wire signed [31:0] sine_value,
    input  wire signed [31:0] sine_amp,
    input  wire signed [31:0] sine_den_min,
    output reg  signed [31:0] field_out
);
    localparam [2:0] OP_DIV = 3'b100;

    // Q16.16 constants
    localparam signed [31:0] C_0P125 = 32'sh00002000;
    localparam signed [31:0] C_0P25 = 32'sh00004000;
    localparam signed [31:0] C_0P375 = 32'sh00006000;
    localparam signed [31:0] C_0P5 = 32'sh00008000;
    localparam signed [31:0] C_0P75 = 32'sh0000c000;
    localparam signed [31:0] C_1P0 = 32'sh00010000;
    localparam signed [31:0] C_1P5 = 32'sh00018000;
    localparam signed [31:0] C_2P0 = 32'sh00020000;
    localparam signed [31:0] C_3P0 = 32'sh00030000;
    localparam signed [31:0] C_4P0 = 32'sh00040000;

    wire sign_field;
    wire [31:0] abs_field;
    wire signed [31:0] sine_den_min_abs;
    wire signed [31:0] den_min_eff;
    wire signed [31:0] sine_amp_sin;
    wire signed [31:0] mod_factor_raw;
    wire signed [31:0] mod_factor;
    wire signed [31:0] sine_scaled_abs;
    reg signed [31:0] shaped_abs;

    assign sign_field = field_in[31];
    assign abs_field = field_in[31] ? -{field_in[31],field_in} : field_in;
    assign sine_den_min_abs = (sine_den_min == 32'sh80000000) ? 32'sh7fffffff : sine_den_min[31] ? -sine_den_min : sine_den_min;
    assign den_min_eff = (sine_den_min_abs < C_0P125) ? C_0P25 : sine_den_min_abs;

    q16_16_multiplier u_mul_amp_sin (
        .a(sine_amp),
        .b(sine_value),
        .y(sine_amp_sin)
    );

    q16_16_adder u_add_mod (
        .a(C_1P0),
        .b(sine_amp_sin),
        .y(mod_factor_raw)
    );

    assign mod_factor = (mod_factor_raw < C_0P125) ? C_0P125 : mod_factor_raw;

    q16_16_multiplier u_mul_den_mod (
        .a(abs_field[31] ? 32'sh7fffffff : abs_field),
        .b(mod_factor),
        .y(sine_scaled_abs)
    );

    always @* begin
        shaped_abs = abs_field;
        field_out = field_in;

        if (opcode == OP_DIV) begin
            case (type_tag[7:6])
                // 00: direct denominator pass-through
                2'b00: begin
                    field_out = field_in;
                end

                // 01: clamp denominator magnitude to at least 0.25
                2'b01: begin
                    if (abs_field < C_0P25) begin
                        shaped_abs = C_0P25;
                    end else begin
                        shaped_abs = abs_field;
                    end
                    field_out = sign_field ? -shaped_abs : shaped_abs;
                end

                // 10: waveform quantization to coarse power-of-two buckets
                2'b10: begin
                    if (abs_field < C_0P375) begin
                        shaped_abs = C_0P25;
                    end else if (abs_field < C_0P75) begin
                        shaped_abs = C_0P5;
                    end else if (abs_field < C_1P5) begin
                        shaped_abs = C_1P0;
                    end else if (abs_field < C_3P0) begin
                        shaped_abs = C_2P0;
                    end else begin
                        shaped_abs = C_4P0;
                    end
                    field_out = sign_field ? -shaped_abs : shaped_abs;
                end

                // 11: sinusoidal modulation with denominator floor for stability.
                default: begin
                    if (sine_enable) begin
                        shaped_abs = sine_scaled_abs;
                        if (shaped_abs < den_min_eff) begin
                            shaped_abs = den_min_eff;
                        end
                        field_out = sign_field ? -shaped_abs : shaped_abs;
                    end else begin
                        if (abs_field < den_min_eff) begin
                            shaped_abs = den_min_eff;
                        end else begin
                            shaped_abs = abs_field;
                        end
                        field_out = sign_field ? -shaped_abs : shaped_abs;
                    end
                end
            endcase
        end
    end
endmodule
