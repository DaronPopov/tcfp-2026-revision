// q16_16_tanh_lut.v
//
// Purely combinational piecewise-constant tanh approximation in Q16.16.
//
// 64 magnitude segments covering [0, 4.0), each 0.0625 wide.
// Each segment returns tanh(midpoint) — maximum error < 0.032 (3.2%).
// |x| >= 4.0 returns ±1.0 (tanh saturates to 0.9993 at x=4).
//
// Resource estimate: ~48 LUT6 for the case mux (32-bit output, 6-bit select)
//                    ~4 LUT6 for abs/sign/clamp logic
//                    Total: ~52 LUT6 per instance.
//
// Segment index: x_abs[17:12] — floor(|x| / 0.0625) for |x| in [0, 4).
//   x_abs in Q16.16: integer in bits [31:16], frac in [15:0].
//   (x_abs >> 12)[5:0] = floor(|x| * 16) = segment index.
//
// Zero latency — synthesises to LUT trees only, no registers.
`default_nettype none
module q16_16_tanh_lut (
    input  wire signed [31:0] x,
    output reg  signed [31:0] y
);
    wire [31:0] x_abs = x[31] ? -{x[31],x} : x;
    wire               x_neg  = x[31];
    wire [5:0]         seg    = x_abs[17:12];   // 64 segments over [0, 4)

    reg signed [31:0] y_pos;
    always @* begin
        case (seg)
        6'd 0: y_pos = 32'h000007FF;  // tanh(0.03125) = 0.031240
        6'd 1: y_pos = 32'h000017EE;  // tanh(0.09375) = 0.093476
        6'd 2: y_pos = 32'h000027AD;  // tanh(0.15625) = 0.154991
        6'd 3: y_pos = 32'h00003720;  // tanh(0.21875) = 0.215326
        6'd 4: y_pos = 32'h00004629;  // tanh(0.28125) = 0.274062
        6'd 5: y_pos = 32'h000054B1;  // tanh(0.34375) = 0.330821
        6'd 6: y_pos = 32'h000062A2;  // tanh(0.40625) = 0.385284
        6'd 7: y_pos = 32'h00006FEC;  // tanh(0.46875) = 0.437189
        6'd 8: y_pos = 32'h00007C81;  // tanh(0.53125) = 0.486336
        6'd 9: y_pos = 32'h00008858;  // tanh(0.59375) = 0.532587
        6'd10: y_pos = 32'h0000936C;  // tanh(0.65625) = 0.575862
        6'd11: y_pos = 32'h00009DBB;  // tanh(0.71875) = 0.616134
        6'd12: y_pos = 32'h0000A747;  // tanh(0.78125) = 0.653424
        6'd13: y_pos = 32'h0000B013;  // tanh(0.84375) = 0.687790
        6'd14: y_pos = 32'h0000B826;  // tanh(0.90625) = 0.719328
        6'd15: y_pos = 32'h0000BF87;  // tanh(0.96875) = 0.748154
        6'd16: y_pos = 32'h0000C640;  // tanh(1.03125) = 0.774409
        6'd17: y_pos = 32'h0000CC5A;  // tanh(1.09375) = 0.798243
        6'd18: y_pos = 32'h0000D1DF;  // tanh(1.15625) = 0.819814
        6'd19: y_pos = 32'h0000D6DB;  // tanh(1.21875) = 0.839285
        6'd20: y_pos = 32'h0000DB58;  // tanh(1.28125) = 0.856818
        6'd21: y_pos = 32'h0000DF61;  // tanh(1.34375) = 0.872570
        6'd22: y_pos = 32'h0000E2FE;  // tanh(1.40625) = 0.886695
        6'd23: y_pos = 32'h0000E63B;  // tanh(1.46875) = 0.899339
        6'd24: y_pos = 32'h0000E920;  // tanh(1.53125) = 0.910638
        6'd25: y_pos = 32'h0000EBB4;  // tanh(1.59375) = 0.920722
        6'd26: y_pos = 32'h0000EE01;  // tanh(1.65625) = 0.929710
        6'd27: y_pos = 32'h0000F00E;  // tanh(1.71875) = 0.937712
        6'd28: y_pos = 32'h0000F1E0;  // tanh(1.78125) = 0.944829
        6'd29: y_pos = 32'h0000F37F;  // tanh(1.84375) = 0.951154
        6'd30: y_pos = 32'h0000F4EF;  // tanh(1.90625) = 0.956769
        6'd31: y_pos = 32'h0000F635;  // tanh(1.96875) = 0.961752
        6'd32: y_pos = 32'h0000F757;  // tanh(2.03125) = 0.966170
        6'd33: y_pos = 32'h0000F858;  // tanh(2.09375) = 0.970086
        6'd34: y_pos = 32'h0000F93B;  // tanh(2.15625) = 0.973554
        6'd35: y_pos = 32'h0000FA04;  // tanh(2.21875) = 0.976625
        6'd36: y_pos = 32'h0000FAB6;  // tanh(2.28125) = 0.979344
        6'd37: y_pos = 32'h0000FB54;  // tanh(2.34375) = 0.981749
        6'd38: y_pos = 32'h0000FBDF;  // tanh(2.40625) = 0.983876
        6'd39: y_pos = 32'h0000FC5B;  // tanh(2.46875) = 0.985757
        6'd40: y_pos = 32'h0000FCC8;  // tanh(2.53125) = 0.987420
        6'd41: y_pos = 32'h0000FD28;  // tanh(2.59375) = 0.988890
        6'd42: y_pos = 32'h0000FD7D;  // tanh(2.65625) = 0.990189
        6'd43: y_pos = 32'h0000FDC8;  // tanh(2.71875) = 0.991337
        6'd44: y_pos = 32'h0000FE0B;  // tanh(2.78125) = 0.992351
        6'd45: y_pos = 32'h0000FE45;  // tanh(2.84375) = 0.993247
        6'd46: y_pos = 32'h0000FE79;  // tanh(2.90625) = 0.994038
        6'd47: y_pos = 32'h0000FEA7;  // tanh(2.96875) = 0.994737
        6'd48: y_pos = 32'h0000FECF;  // tanh(3.03125) = 0.995354
        6'd49: y_pos = 32'h0000FEF3;  // tanh(3.09375) = 0.995899
        6'd50: y_pos = 32'h0000FF13;  // tanh(3.15625) = 0.996380
        6'd51: y_pos = 32'h0000FF2F;  // tanh(3.21875) = 0.996804
        6'd52: y_pos = 32'h0000FF47;  // tanh(3.28125) = 0.997179
        6'd53: y_pos = 32'h0000FF5D;  // tanh(3.34375) = 0.997510
        6'd54: y_pos = 32'h0000FF70;  // tanh(3.40625) = 0.997803
        6'd55: y_pos = 32'h0000FF81;  // tanh(3.46875) = 0.998060
        6'd56: y_pos = 32'h0000FF90;  // tanh(3.53125) = 0.998288
        6'd57: y_pos = 32'h0000FF9D;  // tanh(3.59375) = 0.998489
        6'd58: y_pos = 32'h0000FFA9;  // tanh(3.65625) = 0.998667
        6'd59: y_pos = 32'h0000FFB3;  // tanh(3.71875) = 0.998823
        6'd60: y_pos = 32'h0000FFBC;  // tanh(3.78125) = 0.998961
        6'd61: y_pos = 32'h0000FFC4;  // tanh(3.84375) = 0.999083
        6'd62: y_pos = 32'h0000FFCB;  // tanh(3.90625) = 0.999191
        6'd63: y_pos = 32'h0000FFD1;  // tanh(3.96875) = 0.999286
        default: y_pos = 32'h00010000; // |x| >= 4.0 -> +1.0
        endcase
    end

    always @* begin
        if (x == 0) y = 0;
        else if (|x_abs[31:18]) y = x_neg ? -32'sd65536 : 32'sd65536;
        else y = x_neg ? -y_pos : y_pos;
    end

endmodule
`default_nettype wire
