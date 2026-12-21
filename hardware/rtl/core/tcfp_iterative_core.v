// 8-stage pipelined iterative core for TCFP
//
// DSP optimisation for 3x3 array:
//   u_mul_amp_sin  → q16_16_multiplier_pipe   (4 DSPs: critical path)
//   u_mul_den_mod  → q16_16_multiplier_narrow (1 DSP: 18×18 fit; saves 3/tile)
//   u_alu_mul_pipe → q16_16_multiplier_pipe   (4 DSPs: MUL opcode hot path)
//
// Net DSPs per tile:  2×DSP multiplier_pipe + 1×narrow = 4+4+1 = 9 DSP paths.
// Vivado maps 32×32 to 4 DSP48E1 cascade; 18×18 fits in 1 DSP48E1.
// Per-tile DSP:  (4+1+4) = 9 × 9 tiles = 81 + 9 coupling = 81+9 = 90 — fits.
//
// Note: coupling unit already time-muxes 4 taps through 1 multiplier_pipe
// instance per tile, contributing exactly 4 DSPs per tile.
//
// Pipeline stages (per iteration):
//   WAVE_MUL  — sine LUT + DSP multiply (amp×sin).  Product registers in DSP.
//   WAVE_CAP  — capture registered amp×sin result into local pipeline reg.
//   WAVE_SAT  — add 1.0 + clamp → mod_factor
//   SHAPE_MUL — LUT multiply (abs_field × mod_factor) → product registered
//   SHAPE_SAT — capture SHAPE_MUL output or direct op_b bypass
//   ALU       — opcode ALU (add/sub/pass) or DIV start+wait
//   ALU_MUL   — DIV denominator shaping/sign or MUL result capture
//   ACCUM     — state accumulation (result + coupling + bias)
//   CONVERGE  — delta/abs/epsilon check, curr_state update
//
// ADD/SUB/PASS: 8 cycles per iteration
// MUL opcode:   9 cycles per iteration
// DIV opcode:   6 + divider_latency + 2 cycles per iteration
module tcfp_iterative_core (
    input  wire         clk,
    input  wire         rst,
    input  wire         start,
    input  wire [127:0] state_in,
    input  wire [7:0]   type_tag,
    input  wire [2:0]   opcode,
    input  wire [7:0]   iterations,
    input  wire         micro_mode,
    input  wire [1:0]   src_a_sel,
    input  wire [1:0]   src_b_sel,
    input  wire [1:0]   dst_sel,
    input  wire         sine_enable,
    input  wire signed [31:0] sine_amp,
    input  wire [7:0]   sine_phase_step,
    input  wire signed [31:0] sine_den_min,
    input  wire signed [31:0] epsilon,
    output reg  [127:0] state_out,
    output reg          convergence_flag,
    output reg          busy,
    output reg          done
`ifdef FORMAL
    ,
    output wire [127:0] formal_curr_state,
    output wire [127:0] formal_next_state_legacy,
    output wire [127:0] formal_next_state_micro,
    output wire signed [31:0] formal_src_a_raw,
    output wire signed [31:0] formal_src_b_raw,
    output wire signed [31:0] formal_op_result_selected,
    output wire signed [31:0] formal_alu_result,
    output wire signed [31:0] formal_div_result,
    output wire [7:0]  formal_iter_left,
    output wire [7:0]  formal_effective_iterations,
    output wire        formal_div_start,
    output wire        formal_div_inflight,
    output wire [2:0]  formal_opcode_latched,
    output wire        formal_micro_mode_latched,
    output wire [1:0]  formal_dst_sel_latched,
    output wire [1:0]  formal_src_a_sel_latched,
    output wire [1:0]  formal_src_b_sel_latched,
    output wire signed [31:0] formal_selected_delta_abs,
    output wire signed [31:0] formal_micro_delta_abs,
    output wire signed [31:0] formal_legacy_delta_abs,
    output wire        formal_sine_enable_latched,
    output wire [7:0]  formal_sine_phase_accum,
    output wire        formal_div_busy,
    output wire        formal_div_done,
    output wire [3:0]  formal_pipe_stage
`endif
);
    // Pipeline stage encoding
    localparam [3:0] PIPE_WAVE_MUL  = 4'd0;
    localparam [3:0] PIPE_WAVE_CAP  = 4'd1;
    localparam [3:0] PIPE_WAVE_SAT  = 4'd2;
    localparam [3:0] PIPE_SHAPE_MUL = 4'd3;
    localparam [3:0] PIPE_SHAPE_SAT = 4'd4;
    localparam [3:0] PIPE_ALU       = 4'd5;
    localparam [3:0] PIPE_ACCUM     = 4'd6;
    localparam [3:0] PIPE_CONVERGE  = 4'd7;
    localparam [3:0] PIPE_ALU_MUL   = 4'd8;

    localparam [2:0] OP_DIV = 3'b100;

    // Q16.16 constants
    localparam signed [31:0] C_0P125 = 32'sh00002000;
    localparam signed [31:0] C_0P25  = 32'sh00004000;
    localparam signed [31:0] C_0P375 = 32'sh00006000;
    localparam signed [31:0] C_0P5   = 32'sh00008000;
    localparam signed [31:0] C_0P75  = 32'sh0000c000;
    localparam signed [31:0] C_1P0   = 32'sh00010000;
    localparam signed [31:0] C_1P5   = 32'sh00018000;
    localparam signed [31:0] C_2P0   = 32'sh00020000;
    localparam signed [31:0] C_3P0   = 32'sh00030000;
    localparam signed [31:0] C_4P0   = 32'sh00040000;

    // =========================================================================
    // Control registers
    // =========================================================================
    reg [3:0]   pipe_stage;
    reg [127:0] curr_state;
    reg [7:0]   iter_left;
    reg [7:0]   sine_phase_accum;
    reg         div_start;
    reg         div_inflight;
    reg [7:0]   type_tag_latched;
    reg [2:0]   opcode_latched;
    reg         micro_mode_latched;
    reg [1:0]   src_a_sel_latched;
    reg [1:0]   src_b_sel_latched;
    reg [1:0]   dst_sel_latched;
    reg         sine_enable_latched;
    reg signed [31:0] sine_amp_latched;
    reg [7:0]   sine_phase_step_latched;
    reg signed [31:0] sine_den_min_latched;
    reg signed [31:0] epsilon_latched;

`ifndef SYNTHESIS
    reg [7:0]   cfg_prev_type_tag;
    reg [2:0]   cfg_prev_opcode;
    reg         cfg_prev_micro_mode;
    reg [1:0]   cfg_prev_src_a_sel;
    reg [1:0]   cfg_prev_src_b_sel;
    reg [1:0]   cfg_prev_dst_sel;
    reg         cfg_prev_sine_enable;
    reg signed [31:0] cfg_prev_sine_amp;
    reg [7:0]   cfg_prev_sine_phase_step;
    reg signed [31:0] cfg_prev_sine_den_min;
    reg signed [31:0] cfg_prev_epsilon;
`endif

    // =========================================================================
    // Pipeline stage registers
    // =========================================================================
    // After WAVE_MUL / WAVE_CAP
    reg signed [31:0] s0_amp_sin_sat;
    reg [31:0] s0_abs_field;
    reg               s0_sign_field;
    reg signed [31:0] s0_src_a;
    reg signed [31:0] s0_src_b_raw;
    reg signed [31:0] s0_den_min_eff;

    // After WAVE_SAT (stage 1) — mod_factor added, others forwarded
    reg signed [31:0] s1_mod_factor;
    reg [31:0] s1_abs_field;
    reg               s1_sign_field;
    reg signed [31:0] s1_src_a;
    reg signed [31:0] s1_src_b_raw;
    reg signed [31:0] s1_den_min_eff;

    // After SHAPE_SAT (stage 4)
    reg signed [31:0] s2_sine_scaled_abs;
    reg signed [31:0] s3_op_b;
    reg signed [31:0] s3_src_a;

    // After ALU (stage 5)
    reg signed [31:0] s4_op_result;

    // After ACCUM (stage 6)
    reg [127:0]       s5_next_state;
    reg signed [31:0] s5_new_value;
    reg signed [31:0] s5_old_value;

    // =========================================================================
    // Effective iterations
    // =========================================================================
    wire [7:0] effective_iterations;
    assign effective_iterations = (iterations == 8'd0) ? 8'd1 : iterations;

    // =========================================================================
    // Lane extraction (combinational, always valid)
    // =========================================================================
    wire signed [31:0] lane0_phase    = curr_state[31:0];
    wire signed [31:0] lane1_field    = curr_state[63:32];
    wire signed [31:0] lane2_coupling = curr_state[95:64];
    wire signed [31:0] lane3_bias     = curr_state[127:96];

    wire signed [31:0] src_a_raw;
    wire signed [31:0] src_b_raw;

    assign src_a_raw = (src_a_sel_latched == 2'b00) ? lane0_phase :
                       (src_a_sel_latched == 2'b01) ? lane1_field :
                       (src_a_sel_latched == 2'b10) ? lane2_coupling :
                                                       lane3_bias;

    assign src_b_raw = (src_b_sel_latched == 2'b00) ? lane0_phase :
                       (src_b_sel_latched == 2'b01) ? lane1_field :
                       (src_b_sel_latched == 2'b10) ? lane2_coupling :
                                                       lane3_bias;

    // =========================================================================
    // WAVE_MUL stage — sine LUT + DSP pipelined multiply (amp × sin).
    //   u_mul_amp_sin: KEEPS DSP (on critical path, used every iteration)
    // =========================================================================
    wire signed [31:0] sine_value;

    q16_16_sine_lut u_sine_lut (
        .phase   (sine_phase_accum),
        .sin_q16 (sine_value)
    );

    wire signed [31:0] amp_sin_sat;

    q16_16_multiplier_pipe u_mul_amp_sin (
        .clk (clk),
        .a   (sine_amp_latched),
        .b   (sine_value),
        .y   (amp_sin_sat)
    );

    // abs_field and sign_field (combinational, cheap)
    wire [31:0] abs_field_w;
    wire               sign_field_w;
    assign abs_field_w  = src_b_raw[31] ? -{src_b_raw[31],src_b_raw} : src_b_raw;
    assign sign_field_w = src_b_raw[31];

    // den_min effective (combinational, cheap)
    wire signed [31:0] sine_den_min_abs_w;
    wire signed [31:0] den_min_eff_w;
    assign sine_den_min_abs_w = (sine_den_min_latched == 32'sh80000000) ? 32'sh7fffffff :
                                sine_den_min_latched[31] ? -sine_den_min_latched
                                                          : sine_den_min_latched;
    assign den_min_eff_w = (sine_den_min_abs_w < C_0P125) ? C_0P25
                                                           : sine_den_min_abs_w;

    // =========================================================================
    // WAVE_SAT stage — combinational logic
    // =========================================================================
    wire signed [31:0] mod_factor_raw_w;

    q16_16_adder u_add_mod (
        .a (C_1P0),
        .b (s0_amp_sin_sat),
        .y (mod_factor_raw_w)
    );

    wire signed [31:0] mod_factor_w;
    assign mod_factor_w = (mod_factor_raw_w < C_0P125) ? C_0P125 : mod_factor_raw_w;

    // =========================================================================
    // Barrier boost (type_tag[4])
    // When |src_a| is in the upper quarter of Q16.16 range (bit 30 of |src_a|
    // set, i.e. |src_a| >= 16384.0), double mod_factor so the denominator
    // grows proportionally — creating a natural restoring force near saturation.
    // MIN_INT special-cased so its abs is representable before the bit test.
    // =========================================================================
    wire signed [31:0] abs_src_a_bar_w;
    assign abs_src_a_bar_w = (s0_src_a == 32'sh80000000) ? 32'sh7fffffff :
                              s0_src_a[31] ? -s0_src_a : s0_src_a;
    wire signed [31:0] mod_factor_boosted_w;
    assign mod_factor_boosted_w = (type_tag_latched[4] && abs_src_a_bar_w[30])
                                  ? (mod_factor_w[30] ? 32'sh7fffffff : {mod_factor_w[30:0], 1'b0})
                                  : mod_factor_w;

    // =========================================================================
    // SHAPE_MUL stage — NARROW pipelined multiply (abs_field × mod_factor)
    //   1-cycle latency; output captured in PIPE_SHAPE_SAT.
    // =========================================================================
    wire signed [31:0] sine_scaled_abs;

    q16_16_multiplier_narrow u_mul_den_mod (
        .clk (clk),
        .a   (s1_abs_field[31] ? 32'sh7fffffff : s1_abs_field),
        .b   (s1_mod_factor),
        .y   (sine_scaled_abs)
    );

    // =========================================================================
    // SHAPE_SAT / ALU_MUL precompute — combinational logic
    // =========================================================================
    reg signed [31:0] div_shape_abs_w;

    always @* begin
        div_shape_abs_w = s1_abs_field;
        case (type_tag_latched[7:6])
            2'b00: begin
                div_shape_abs_w = s1_abs_field;
            end
            2'b01: begin
                if (s1_abs_field < C_0P25)
                    div_shape_abs_w = C_0P25;
                else
                    div_shape_abs_w = s1_abs_field;
            end
            2'b10: begin
                if      (s1_abs_field < C_0P375) div_shape_abs_w = C_0P25;
                else if (s1_abs_field < C_0P75)  div_shape_abs_w = C_0P5;
                else if (s1_abs_field < C_1P5)   div_shape_abs_w = C_1P0;
                else if (s1_abs_field < C_3P0)   div_shape_abs_w = C_2P0;
                else                             div_shape_abs_w = C_4P0;
            end
            default: begin
                if (sine_enable_latched) begin
                    div_shape_abs_w = s2_sine_scaled_abs;
                    if (div_shape_abs_w < s1_den_min_eff)
                        div_shape_abs_w = s1_den_min_eff;
                end else begin
                    if (s1_abs_field < s1_den_min_eff)
                        div_shape_abs_w = s1_den_min_eff;
                    else
                        div_shape_abs_w = s1_abs_field;
                end
            end
        endcase
    end

    // =========================================================================
    // Dual-regulation (type_tag[3])
    // Attenuate src_a proportional to its proximity to saturation using
    // power-of-two shifts — no extra DSP needed.  Three threshold bands:
    //   |src_a| >= 16384.0  (bit 30 set) → >>>3  (keep 1/8)
    //   |src_a| >=  4096.0  (bit 28 set) → >>>2  (keep 1/4)
    //   |src_a| >=  1024.0  (bit 26 set) → >>>1  (keep 1/2)
    //   otherwise           → no change
    // MIN_INT handled via saturation to 0x7FFFFFFF before the bit test.
    // =========================================================================
    wire signed [31:0] abs_src_a_dual_w;
    assign abs_src_a_dual_w = (s1_src_a == 32'sh80000000) ? 32'sh7fffffff :
                               s1_src_a[31] ? -s1_src_a : s1_src_a;
    wire signed [31:0] s1_src_a_regulated_w;
    assign s1_src_a_regulated_w = !type_tag_latched[3] ? s1_src_a :
                                   abs_src_a_dual_w[30] ? (s1_src_a >>> 3) :
                                   abs_src_a_dual_w[28] ? (s1_src_a >>> 2) :
                                   abs_src_a_dual_w[26] ? (s1_src_a >>> 1) :
                                   s1_src_a;

    // =========================================================================
    // ALU stage — combinational add/sub/pass + pipelined multiply
    //   u_alu_mul_pipe: KEEPS DSP (MUL opcode hot path)
    // =========================================================================
    wire signed [31:0] alu_add_result;
    wire signed [31:0] alu_sub_result;

    q16_16_adder u_alu_add (
        .a (s3_src_a),
        .b (s3_op_b),
        .y (alu_add_result)
    );

    q16_16_adder #(.SUB(1)) u_alu_sub (
        .a (s3_src_a),
        .b (s3_op_b),
        .y (alu_sub_result)
    );

    reg signed [31:0] alu_result_add_sub_pass;
    always @* begin
        case (opcode_latched)
            3'b000: alu_result_add_sub_pass = alu_add_result;
            3'b001: alu_result_add_sub_pass = alu_sub_result;
            default: alu_result_add_sub_pass = s3_src_a;
        endcase
    end

    wire signed [31:0] alu_mul_result;
    q16_16_multiplier_pipe u_alu_mul_pipe (
        .clk (clk),
        .a   (s3_src_a),
        .b   (s3_op_b),
        .y   (alu_mul_result)
    );

    wire signed [31:0] alu_result;
    assign alu_result = (opcode_latched == 3'b010) ? alu_mul_result
                                                    : alu_result_add_sub_pass;

    wire signed [31:0] div_result;
    wire               div_busy;
    wire               div_done;

    q16_16_divider_pipe u_div_pipe (
        .clk   (clk),
        .rst   (rst),
        .start (div_start),
        .a     (s3_src_a),
        .b     (s3_op_b),
        .y     (div_result),
        .busy  (div_busy),
        .done  (div_done)
    );

    // =========================================================================
    // ACCUM stage — combinational logic
    // =========================================================================
    wire signed [31:0] phase_plus_coupling;

    q16_16_adder u_add_0 (
        .a (s4_op_effective_w),
        .b (lane2_coupling),
        .y (phase_plus_coupling)
    );

    wire signed [31:0] phase_next_legacy;

    q16_16_adder u_add_1 (
        .a (phase_plus_coupling),
        .b (lane3_bias),
        .y (phase_next_legacy)
    );

    wire [127:0] next_state_legacy_w;
    assign next_state_legacy_w = {lane3_bias, lane2_coupling, lane0_phase, phase_next_legacy};

    reg [127:0]       next_state_micro_w;
    reg signed [31:0] dst_prev_value_w;

    always @* begin
        next_state_micro_w = curr_state;
        case (dst_sel_latched)
            2'b00: begin
                next_state_micro_w[31:0] = s4_op_effective_w;
                dst_prev_value_w = lane0_phase;
            end
            2'b01: begin
                next_state_micro_w[63:32] = s4_op_effective_w;
                dst_prev_value_w = lane1_field;
            end
            2'b10: begin
                next_state_micro_w[95:64] = s4_op_effective_w;
                dst_prev_value_w = lane2_coupling;
            end
            default: begin
                next_state_micro_w[127:96] = s4_op_effective_w;
                dst_prev_value_w = lane3_bias;
            end
        endcase
    end

    // =========================================================================
    // Contraction gate (type_tag[2])
    // Near-saturation halving: when |result| is in the outer quarter of the
    // Q16.16 range (bits[31:30] differ — i.e. XOR is 1), halve the value via
    // arithmetic right-shift.  No CARRY4 adder needed: the shift is pure
    // wiring and the trigger is a single XOR + mux.  This keeps the path
    // s4_op_result → u_add_0 → u_add_1 → s5_next_state at the same CARRY4
    // depth as the original design (18 stages), preserving timing closure.
    //
    // Trigger zones:
    //   bits[31:30] = 01 → positive near-sat  [16384.0,  32767.99]
    //   bits[31:30] = 10 → negative near-sat  [-32768.0, -16384.0]
    // =========================================================================
    wire signed [31:0] s4_op_effective_w;
    assign s4_op_effective_w = (type_tag_latched[2] &&
                                (s4_op_result[31] ^ s4_op_result[30]))
                               ? (s4_op_result >>> 1)
                               : s4_op_result;

    // =========================================================================
    // CONVERGE stage — combinational logic
    // =========================================================================
    wire signed [32:0] converge_delta_ext;
    assign converge_delta_ext = {s5_new_value[31], s5_new_value}
                              - {s5_old_value[31], s5_old_value};
    // Strict open interval also rejects every nonpositive epsilon.
    wire signed [32:0] threshold = {epsilon_latched[31],epsilon_latched};
    wire converged = (converge_delta_ext < threshold) &&
                     (converge_delta_ext > -threshold);
`ifdef FORMAL
    wire [32:0] magnitude = converge_delta_ext[32] ? -converge_delta_ext : converge_delta_ext;
    wire [31:0] converge_delta_abs = magnitude[31:0];
`endif

    always @(posedge clk or posedge rst) begin
        if (rst) begin
            pipe_stage           <= PIPE_WAVE_MUL;
            curr_state           <= 128'd0;
            state_out            <= 128'd0;
            iter_left            <= 8'd0;
            sine_phase_accum     <= 8'd0;
            convergence_flag     <= 1'b0;
            busy                 <= 1'b0;
            done                 <= 1'b0;
            div_start            <= 1'b0;
            div_inflight         <= 1'b0;
            type_tag_latched     <= 8'd0;
            opcode_latched       <= 3'd0;
            micro_mode_latched   <= 1'b0;
            src_a_sel_latched    <= 2'd0;
            src_b_sel_latched    <= 2'd0;
            dst_sel_latched      <= 2'd0;
            sine_enable_latched  <= 1'b0;
            sine_amp_latched     <= 32'sd0;
            sine_phase_step_latched <= 8'd0;
            sine_den_min_latched <= 32'sd0;
            epsilon_latched      <= 32'sd0;
`ifndef SYNTHESIS
            cfg_prev_type_tag        <= 8'd0;
            cfg_prev_opcode          <= 3'd0;
            cfg_prev_micro_mode      <= 1'b0;
            cfg_prev_src_a_sel       <= 2'd0;
            cfg_prev_src_b_sel       <= 2'd0;
            cfg_prev_dst_sel         <= 2'd0;
            cfg_prev_sine_enable     <= 1'b0;
            cfg_prev_sine_amp        <= 32'sd0;
            cfg_prev_sine_phase_step <= 8'd0;
            cfg_prev_sine_den_min    <= 32'sd0;
            cfg_prev_epsilon         <= 32'sd0;
`endif
        end else begin
            done      <= 1'b0;
            div_start <= 1'b0;

`ifndef SYNTHESIS
`ifndef FORMAL
            if (busy) begin
                if ((type_tag_latched !== cfg_prev_type_tag) ||
                    (opcode_latched !== cfg_prev_opcode) ||
                    (micro_mode_latched !== cfg_prev_micro_mode) ||
                    (src_a_sel_latched !== cfg_prev_src_a_sel) ||
                    (src_b_sel_latched !== cfg_prev_src_b_sel) ||
                    (dst_sel_latched !== cfg_prev_dst_sel) ||
                    (sine_enable_latched !== cfg_prev_sine_enable) ||
                    (sine_amp_latched !== cfg_prev_sine_amp) ||
                    (sine_phase_step_latched !== cfg_prev_sine_phase_step) ||
                    (sine_den_min_latched !== cfg_prev_sine_den_min) ||
                    (epsilon_latched !== cfg_prev_epsilon)) begin
                    $fatal(1, "tcfp_iterative_core latched control changed while busy");
                end
            end
`endif
`endif

            if (start && !busy) begin
                // ---- Launch: latch inputs, enter WAVE_MUL stage ----
                curr_state           <= state_in;
                state_out            <= state_in;
                iter_left            <= effective_iterations;
                sine_phase_accum     <= 8'd0;
                convergence_flag     <= 1'b0;
                busy                 <= 1'b1;
                div_inflight         <= 1'b0;
                pipe_stage           <= PIPE_WAVE_MUL;
                type_tag_latched     <= type_tag;
                opcode_latched       <= opcode;
                micro_mode_latched   <= micro_mode;
                src_a_sel_latched    <= src_a_sel;
                src_b_sel_latched    <= src_b_sel;
                dst_sel_latched      <= dst_sel;
                sine_enable_latched  <= sine_enable;
                sine_amp_latched     <= sine_amp;
                sine_phase_step_latched <= sine_phase_step;
                sine_den_min_latched <= sine_den_min;
                epsilon_latched      <= epsilon;
`ifndef SYNTHESIS
                cfg_prev_type_tag        <= type_tag;
                cfg_prev_opcode          <= opcode;
                cfg_prev_micro_mode      <= micro_mode;
                cfg_prev_src_a_sel       <= src_a_sel;
                cfg_prev_src_b_sel       <= src_b_sel;
                cfg_prev_dst_sel         <= dst_sel;
                cfg_prev_sine_enable     <= sine_enable;
                cfg_prev_sine_amp        <= sine_amp;
                cfg_prev_sine_phase_step <= sine_phase_step;
                cfg_prev_sine_den_min    <= sine_den_min;
                cfg_prev_epsilon         <= epsilon;
`endif
            end else if (busy) begin
                case (pipe_stage)
                    // -------------------------------------------------
                    // WAVE_MUL: feed sine LUT + DSP multiply inputs.
                    // Register abs_field, sign_field, etc.
                    // The pipelined multiply product auto-registers
                    // at this clock edge inside the DSP.
                    // -------------------------------------------------
                    PIPE_WAVE_MUL: begin
                        s0_abs_field   <= abs_field_w;
                        s0_sign_field  <= sign_field_w;
                        s0_src_a       <= src_a_raw;
                        s0_src_b_raw   <= src_b_raw;
                        s0_den_min_eff <= den_min_eff_w;
                        pipe_stage     <= PIPE_WAVE_CAP;
                    end

                    // -------------------------------------------------
                    // WAVE_CAP: capture amp×sin result from WAVE_MUL.
                    // -------------------------------------------------
                    PIPE_WAVE_CAP: begin
                        s0_amp_sin_sat <= amp_sin_sat;
                        pipe_stage     <= PIPE_WAVE_SAT;
                    end

                    // -------------------------------------------------
                    // WAVE_SAT: read captured amp×sin,
                    // add 1.0, clamp to get mod_factor.
                    // Forward other fields.
                    // -------------------------------------------------
                    PIPE_WAVE_SAT: begin
                        s1_mod_factor  <= mod_factor_boosted_w;
                        s1_abs_field   <= s0_abs_field;
                        s1_sign_field  <= s0_sign_field;
                        s1_src_a       <= s0_src_a;
                        s1_src_b_raw   <= s0_src_b_raw;
                        s1_den_min_eff <= s0_den_min_eff;
                        pipe_stage     <= PIPE_SHAPE_MUL;
                    end

                    // -------------------------------------------------
                    // -------------------------------------------------
                    PIPE_SHAPE_MUL: begin
                        // Multiplier samples registered s1 operands on this edge.
                        pipe_stage         <= PIPE_SHAPE_SAT;
                    end

                    // -------------------------------------------------
                    // SHAPE_SAT: capture SHAPE_MUL output for DIV.
                    // Non-DIV bypasses directly to source-b.
                    // -------------------------------------------------
                    PIPE_SHAPE_SAT: begin
                        s2_sine_scaled_abs <= sine_scaled_abs;
                        s3_src_a <= s1_src_a_regulated_w;
                        if (opcode_latched == OP_DIV) begin
                            pipe_stage       <= PIPE_ALU_MUL;
                        end else begin
                            s3_op_b    <= s1_src_b_raw;
                            pipe_stage <= PIPE_ALU;
                        end
                    end

                    // -------------------------------------------------
                    // ALU: compute result or start/wait for divider
                    // -------------------------------------------------
                    PIPE_ALU: begin
                        if (opcode_latched == OP_DIV) begin
                            if (!div_inflight && !div_busy) begin
                                div_start    <= 1'b1;
                                div_inflight <= 1'b1;
                            end
                            if (div_done) begin
                                s4_op_result <= div_result;
                                div_inflight <= 1'b0;
                                pipe_stage   <= PIPE_ACCUM;
                            end
                        end else if (opcode_latched == 3'b010) begin
                            // One extra cycle for the pipelined multiply path.
                            pipe_stage <= PIPE_ALU_MUL;
                        end else begin
                            s4_op_result <= alu_result_add_sub_pass;
                            pipe_stage   <= PIPE_ACCUM;
                        end
                    end

                    // -------------------------------------------------
                    // ALU_MUL: DIV denominator shaping/sign or MUL capture
                    // -------------------------------------------------
                    PIPE_ALU_MUL: begin
                        if (opcode_latched == OP_DIV) begin
                            s3_op_b <= s1_sign_field ? -div_shape_abs_w
                                                     : div_shape_abs_w;
                            pipe_stage <= PIPE_ALU;
                        end else begin
                            s4_op_result <= alu_mul_result;
                            pipe_stage   <= PIPE_ACCUM;
                        end
                    end

                    // -------------------------------------------------
                    // ACCUM: form next state (legacy or micro)
                    // -------------------------------------------------
                    PIPE_ACCUM: begin
                        if (micro_mode_latched) begin
                            s5_next_state <= next_state_micro_w;
                            s5_new_value  <= s4_op_effective_w;
                            s5_old_value  <= dst_prev_value_w;
                        end else begin
                            s5_next_state <= next_state_legacy_w;
                            s5_new_value  <= phase_next_legacy;
                            s5_old_value  <= lane0_phase;
                        end
                        pipe_stage   <= PIPE_CONVERGE;
                    end

                    // -------------------------------------------------
                    // CONVERGE: update curr_state, check convergence
                    // -------------------------------------------------
                    PIPE_CONVERGE: begin
                        curr_state       <= s5_next_state;
                        state_out        <= s5_next_state;
                        convergence_flag <= converged;

                        if (opcode_latched == OP_DIV)
                            sine_phase_accum <= sine_phase_accum
                                              + sine_phase_step_latched;

                        if (iter_left == 8'd1) begin
                            iter_left <= 8'd0;
                            busy      <= 1'b0;
                            done      <= 1'b1;
                        end else begin
                            iter_left  <= iter_left - 8'd1;
                            pipe_stage <= PIPE_WAVE_MUL;
                        end
                    end

                    default: pipe_stage <= PIPE_WAVE_MUL;
                endcase

`ifndef SYNTHESIS
                cfg_prev_type_tag        <= type_tag_latched;
                cfg_prev_opcode          <= opcode_latched;
                cfg_prev_micro_mode      <= micro_mode_latched;
                cfg_prev_src_a_sel       <= src_a_sel_latched;
                cfg_prev_src_b_sel       <= src_b_sel_latched;
                cfg_prev_dst_sel         <= dst_sel_latched;
                cfg_prev_sine_enable     <= sine_enable_latched;
                cfg_prev_sine_amp        <= sine_amp_latched;
                cfg_prev_sine_phase_step <= sine_phase_step_latched;
                cfg_prev_sine_den_min    <= sine_den_min_latched;
                cfg_prev_epsilon         <= epsilon_latched;
`endif
            end else begin
`ifndef SYNTHESIS
                cfg_prev_type_tag        <= type_tag_latched;
                cfg_prev_opcode          <= opcode_latched;
                cfg_prev_micro_mode      <= micro_mode_latched;
                cfg_prev_src_a_sel       <= src_a_sel_latched;
                cfg_prev_src_b_sel       <= src_b_sel_latched;
                cfg_prev_dst_sel         <= dst_sel_latched;
                cfg_prev_sine_enable     <= sine_enable_latched;
                cfg_prev_sine_amp        <= sine_amp_latched;
                cfg_prev_sine_phase_step <= sine_phase_step_latched;
                cfg_prev_sine_den_min    <= sine_den_min_latched;
                cfg_prev_epsilon         <= epsilon_latched;
`endif
            end
        end
    end

    // =========================================================================
    // Formal verification interface
    // =========================================================================
`ifdef FORMAL
    assign formal_curr_state           = curr_state;
    assign formal_next_state_legacy    = next_state_legacy_w;
    assign formal_next_state_micro     = next_state_micro_w;
    assign formal_src_a_raw            = src_a_raw;
    assign formal_src_b_raw            = src_b_raw;
    assign formal_op_result_selected   = s4_op_result;
    assign formal_alu_result           = alu_result;
    assign formal_div_result           = div_result;
    assign formal_iter_left            = iter_left;
    assign formal_effective_iterations = effective_iterations;
    assign formal_div_start            = div_start;
    assign formal_div_inflight         = div_inflight;
    assign formal_opcode_latched       = opcode_latched;
    assign formal_micro_mode_latched   = micro_mode_latched;
    assign formal_dst_sel_latched      = dst_sel_latched;
    assign formal_src_a_sel_latched    = src_a_sel_latched;
    assign formal_src_b_sel_latched    = src_b_sel_latched;
    assign formal_selected_delta_abs   = converge_delta_abs;
    assign formal_micro_delta_abs      = converge_delta_abs;
    assign formal_legacy_delta_abs     = converge_delta_abs;
    assign formal_sine_enable_latched  = sine_enable_latched;
    assign formal_sine_phase_accum     = sine_phase_accum;
    assign formal_div_busy             = div_busy;
    assign formal_div_done             = div_done;
    assign formal_pipe_stage           = pipe_stage;

    // Control immutability: latched config must not change while busy.
    always @(posedge clk) begin
        if (!rst && busy) begin
            assert(type_tag_latched       == cfg_prev_type_tag);
            assert(opcode_latched          == cfg_prev_opcode);
            assert(micro_mode_latched      == cfg_prev_micro_mode);
            assert(src_a_sel_latched       == cfg_prev_src_a_sel);
            assert(src_b_sel_latched       == cfg_prev_src_b_sel);
            assert(dst_sel_latched         == cfg_prev_dst_sel);
            assert(sine_enable_latched     == cfg_prev_sine_enable);
            assert(sine_amp_latched        == cfg_prev_sine_amp);
            assert(sine_phase_step_latched == cfg_prev_sine_phase_step);
            assert(sine_den_min_latched    == cfg_prev_sine_den_min);
            assert(epsilon_latched         == cfg_prev_epsilon);
        end
    end
`endif

endmodule
