module type_adapter_arb2q16_2d (
    input  wire [7:0]  type_tag,
    input  wire [63:0] raw_data_in,
    output reg  [63:0] ext_vec_out
);
    wire [1:0] base_type;
    reg signed [31:0] x0_q16;
    reg signed [31:0] x1_q16;
    reg signed [15:0] s16_0;
    reg signed [15:0] s16_1;
    reg [15:0] u16_0;
    reg [15:0] u16_1;

    assign base_type = type_tag[1:0];

    always @* begin
        x0_q16 = 32'sd0;
        x1_q16 = 32'sd0;

        case (base_type)
            // Base type 0: already packed Q16.16 [x0, x1]
            2'b00: begin
                x0_q16 = raw_data_in[31:0];
                x1_q16 = raw_data_in[63:32];
            end

            // Base type 1: signed int16 pair in raw_data_in[31:0], promoted to Q16.16.
            2'b01: begin
                s16_0 = raw_data_in[15:0];
                s16_1 = raw_data_in[31:16];
                x0_q16 = {{16{s16_0[15]}}, s16_0} <<< 16;
                x1_q16 = {{16{s16_1[15]}}, s16_1} <<< 16;
            end

            // Base type 2: unsigned fractional u16 pair in raw_data_in[31:0].
            // Interpreted as value / 65536 already in Q16.16 raw form.
            2'b10: begin
                u16_0 = raw_data_in[15:0];
                u16_1 = raw_data_in[31:16];
                x0_q16 = {16'd0, u16_0};
                x1_q16 = {16'd0, u16_1};
            end

            default: begin
                x0_q16 = 32'sd0;
                x1_q16 = 32'sd0;
            end
        endcase

        ext_vec_out[31:0] = x0_q16;
        ext_vec_out[63:32] = x1_q16;
    end
endmodule
