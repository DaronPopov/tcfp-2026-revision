// Registered transaction at T0, multiply T1..4, capture T2..5, accumulate T3..6.
`default_nettype none
module tcfp_coupling_unit #(parameter SOURCE_TANH = 0) (
    input  wire        clk,
    input  wire        rst,
    input  wire        start,       // 1-cycle pulse to begin computation

    input  wire signed [31:0] phase_n,
    input  wire signed [31:0] phase_s,
    input  wire signed [31:0] phase_e,
    input  wire signed [31:0] phase_w,
    input  wire signed [31:0] weight_n,
    input  wire signed [31:0] weight_s,
    input  wire signed [31:0] weight_e,
    input  wire signed [31:0] weight_w,

    input  wire        tanh_enable, // when 1: multiply weights by tanh(phase) instead of phase

    output reg  signed [31:0] coupling_accum,
    output reg                done
);

    // -----------------------------------------------------------------------
    // Input snapshot registers — latched on start, used through completion.
    // Breaks the combinational path from live cmd-interface regs into the
    // deep multiply+accumulate datapath.
    // -----------------------------------------------------------------------
    reg signed [31:0] ph_n, ph_s, ph_e, ph_w;
    reg signed [31:0] wt_n, wt_s, wt_e, wt_w;

    // -----------------------------------------------------------------------
    // Pipeline control state
    // -----------------------------------------------------------------------
    reg        busy;
    reg [1:0]  mul_step;  // 0..3: tap index feeding M-stage
    reg        acc_valid; // mul_y holds a valid pipelined product when 1
    reg        add_valid; // mul_y_q holds a valid captured product when 1
    reg [1:0]  acc_step;  // 0..3: tap index being committed in A-stage

    // -----------------------------------------------------------------------
    // The LUT input is the same array snapshot as the linear input.
    // Capture both at acceptance, before tap zero enters the multiplier.
    wire signed [31:0] ph_tap;
    assign ph_tap = (mul_step == 2'd0) ? ph_n :
                    (mul_step == 2'd1) ? ph_s :
                    (mul_step == 2'd2) ? ph_e : ph_w;

    // In an array, phases already contain tanh when tanh_enable is set.
    wire signed [31:0] tanh_n_c, tanh_s_c, tanh_e_c, tanh_w_c;
    generate if (SOURCE_TANH) begin : shared
        assign tanh_n_c = phase_n;
        assign tanh_s_c = phase_s;
        assign tanh_e_c = phase_e;
        assign tanh_w_c = phase_w;
    end else begin : direct
        q16_16_tanh_lut u_tanh_n (.x(phase_n), .y(tanh_n_c));
        q16_16_tanh_lut u_tanh_s (.x(phase_s), .y(tanh_s_c));
        q16_16_tanh_lut u_tanh_e (.x(phase_e), .y(tanh_e_c));
        q16_16_tanh_lut u_tanh_w (.x(phase_w), .y(tanh_w_c));
    end endgenerate

    reg signed [31:0] mul_a;
    always @* begin
        case (mul_step)
            2'd0: mul_a = wt_n;
            2'd1: mul_a = wt_s;
            2'd2: mul_a = wt_e;
            2'd3: mul_a = wt_w;
        endcase
    end

    // Share one product pipe. In linear mode the snapshot is already
    // quantized to the same signed 1/16 grid as multiplier_narrow.
    wire signed [31:0] mul_y;
    q16_16_multiplier_pipe u_mul (.clk(clk), .a(mul_a), .b(ph_tap), .y(mul_y));

    // Stage R/A: capture + saturating accumulator
    // -----------------------------------------------------------------------
    reg signed [31:0] mul_y_q;
    reg signed [31:0] accum;
    wire signed [31:0] add_y;
    q16_16_adder u_add (.a(accum), .b(mul_y_q), .y(add_y));

    // -----------------------------------------------------------------------
    // Sequential control — synchronous reset
    // -----------------------------------------------------------------------
    always @(posedge clk) begin
        if (rst) begin
            busy           <= 1'b0;
            done           <= 1'b0;
            mul_step       <= 2'd0;
            acc_valid      <= 1'b0;
            add_valid      <= 1'b0;
            acc_step       <= 2'd0;
            mul_y_q        <= 32'sd0;
            accum          <= 32'sd0;
            coupling_accum <= 32'sd0;
            ph_n <= 32'sd0; ph_s <= 32'sd0;
            ph_e <= 32'sd0; ph_w <= 32'sd0;
            wt_n <= 32'sd0; wt_s <= 32'sd0;
            wt_e <= 32'sd0; wt_w <= 32'sd0;
        end else begin
            done <= 1'b0;  // default: no done pulse this cycle

            if (start && !busy) begin
                // --- Latch all inputs into snapshot registers ---
                ph_n <= tanh_enable ? tanh_n_c : {phase_n[31:12],12'b0};
                wt_n <= tanh_enable ? weight_n : {weight_n[31:12],12'b0};
                ph_s <= tanh_enable ? tanh_s_c : {phase_s[31:12],12'b0};
                wt_s <= tanh_enable ? weight_s : {weight_s[31:12],12'b0};
                ph_e <= tanh_enable ? tanh_e_c : {phase_e[31:12],12'b0};
                wt_e <= tanh_enable ? weight_e : {weight_e[31:12],12'b0};
                ph_w <= tanh_enable ? tanh_w_c : {phase_w[31:12],12'b0};
                wt_w <= tanh_enable ? weight_w : {weight_w[31:12],12'b0};
                // --- Initialise pipeline ---
                busy      <= 1'b1;
                mul_step  <= 2'd0;
                acc_valid <= 1'b0;
                add_valid <= 1'b0;
                acc_step  <= 2'd0;
                mul_y_q   <= 32'sd0;
                accum     <= 32'sd0;

            end else if (busy) begin

                // Advance tap index feeding the multiplier pipeline.
                if (mul_step < 2'd3)
                    mul_step <= mul_step + 2'd1;

                // First busy cycle primes the multiplier pipeline.
                if (!acc_valid) begin
                    acc_valid <= 1'b1;
                end else begin
                    // From second busy cycle onward mul_y is valid.
                    mul_y_q <= mul_y;

                    // The capture register adds one cycle before accumulation.
                    if (!add_valid) begin
                        add_valid <= 1'b1;
                    end else begin
                        accum <= add_y;
                        if (acc_step == 2'd3) begin
                            // All 4 taps committed — output result and signal done.
                            coupling_accum <= add_y;
                            done           <= 1'b1;
                            busy           <= 1'b0;
                            acc_valid      <= 1'b0;
                            add_valid      <= 1'b0;
                        end else begin
                            acc_step <= acc_step + 2'd1;
                        end
                    end
                end

            end
        end
    end

endmodule
`default_nettype wire
