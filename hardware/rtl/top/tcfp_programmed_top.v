module tcfp_programmed_top (
    input  wire         clk,
    input  wire         rst,
    input  wire         start,
    input  wire [63:0]  raw_data_in,
    input  wire [7:0]   type_tag,
    input  wire [7:0]   adapter_id,
    input  wire [7:0]   flags,
    input  wire [31:0]  sample_id,
    input  wire [31:0]  sequence_id,
    input  wire [255:0] enc_weights,
    input  wire [127:0] enc_biases,
    input  wire [31:0]  kernel_ctrl_word0,
    input  wire [31:0]  kernel_ctrl_word1,
    input  wire [31:0]  kernel_ctrl_word2,
    input  wire [31:0]  kernel_ctrl_word3,
    input  wire [2:0]   program_steps,
    input  wire signed [31:0] epsilon,
    input  wire [127:0] dec_weights,
    input  wire signed [31:0] dec_bias,
    // When asserted, the programmed step loop exits early at any step boundary
    // where the iterative core has signalled convergence.  Tie low (default)
    // for identical behaviour to the original sequential-step design.
    input  wire         convergence_exit_en,
    // Recurrent dispatch: when asserted, the final state_work from each full
    // round of program steps is fed back as the input to the next round,
    // bypassing the encoder.  recurrent_rounds sets the maximum number of
    // rounds (0 → 1 round, identical to non-recurrent behaviour).
    // convergence_exit_en interacts at both the step level (within a round)
    // and at the round level (exits the recurrent loop when converged).
    input  wire         recurrent_mode,
    input  wire [7:0]   recurrent_rounds,
    output wire [383:0] state_stack_out,
    output wire signed [31:0] ext_out,
    output reg          convergence_flag,
    output reg          busy,
    output reg          done
);
    wire [63:0] ext_vec_in;
    wire [127:0] operand_state_seed;
    reg  [127:0] operand_state_latched;
    reg  [127:0] state_work;

    reg          launch_pending;
    reg          core_start;
    reg  [2:0]   step_idx;
    reg  [7:0]   round_idx;

    // Latched versions of recurrent config — sampled at start so undriven
    // input ports from existing testbenches cannot corrupt the FSM.
    reg           convergence_exit_en_lat;
    reg           recurrent_mode_lat;
    reg  [7:0]    recurrent_rounds_lat;

    wire [31:0] active_ctrl_word;
    wire [2:0]  opcode;
    wire        micro_mode;
    wire [1:0]  src_a_sel;
    wire [1:0]  src_b_sel;
    wire [1:0]  dst_sel;
    wire [7:0]  iterations;
    wire        sine_enable;
    wire signed [31:0] sine_amp;
    wire [7:0]  sine_phase_step;
    wire signed [31:0] sine_den_min;

    wire [2:0] steps_nonzero;
    wire [2:0] steps_effective;
    wire       at_last_step;

    // Effective rounds: 0 input maps to 1 round (backward compatible).
    wire [7:0] effective_rounds;
    assign effective_rounds = (recurrent_rounds_lat == 8'd0) ? 8'd1 : recurrent_rounds_lat;

    wire at_last_round;
    assign at_last_round = ((round_idx + 8'd1) >= effective_rounds);

    wire [127:0] core_state_out;
    wire         core_convergence;
    wire         core_busy;
    wire         core_done;

    assign steps_nonzero = (program_steps == 3'd0) ? 3'd1 : program_steps;
    assign steps_effective = (steps_nonzero > 3'd4) ? 3'd4 : steps_nonzero;
    assign at_last_step = ((step_idx + 3'd1) >= steps_effective);

    assign active_ctrl_word =
        (step_idx == 3'd0) ? kernel_ctrl_word0 :
        (step_idx == 3'd1) ? kernel_ctrl_word1 :
        (step_idx == 3'd2) ? kernel_ctrl_word2 :
                             kernel_ctrl_word3;

    type_adapter_arb2q16_2d u_type_adapter (
        .type_tag(type_tag),
        .raw_data_in(raw_data_in),
        .ext_vec_out(ext_vec_in)
    );

    projection_encoder_2d_to_4d u_encoder (
        .ext_vec_in(ext_vec_in),
        .enc_weights(enc_weights),
        .enc_biases(enc_biases),
        .state_proj(operand_state_seed)
    );

    kernel_ctrl_decode u_ctrl_decode (
        .ctrl_word(active_ctrl_word),
        .opcode(opcode),
        .micro_mode(micro_mode),
        .src_a_sel(src_a_sel),
        .src_b_sel(src_b_sel),
        .dst_sel(dst_sel),
        .iterations(iterations),
        .sine_enable(sine_enable),
        .sine_amp(sine_amp),
        .sine_phase_step(sine_phase_step),
        .sine_den_min(sine_den_min)
    );

    tcfp_iterative_core u_iterative_core (
        .clk(clk),
        .rst(rst),
        .start(core_start),
        .state_in(state_work),
        .type_tag(type_tag),
        .opcode(opcode),
        .iterations(iterations),
        .micro_mode(micro_mode),
        .src_a_sel(src_a_sel),
        .src_b_sel(src_b_sel),
        .dst_sel(dst_sel),
        .sine_enable(sine_enable),
        .sine_amp(sine_amp),
        .sine_phase_step(sine_phase_step),
        .sine_den_min(sine_den_min),
        .epsilon(epsilon),
        .state_out(core_state_out),
        .convergence_flag(core_convergence),
        .busy(core_busy),
        .done(core_done)
    );

    projection_decoder_4d_to_1d u_decoder (
        .state_in(state_work),
        .dec_weights(dec_weights),
        .dec_bias(dec_bias),
        .ext_out(ext_out)
    );

    state_stack_384_pack u_stack_pack (
        .type_tag(type_tag),
        .adapter_id(adapter_id),
        .flags(flags),
        .sample_id(sample_id),
        .sequence_id(sequence_id),
        .operand_state(operand_state_latched),
        .final_state(state_work),
        .state_stack(state_stack_out)
    );

    // -------------------------------------------------------------------------
    // Step/Round completion flags (combinational, valid when core_done=1)
    // round_step_done: this step ends the current round (either it was the
    //   last step or convergence early-exit fired within the round).
    // should_exit: the whole operation should terminate now.
    // -------------------------------------------------------------------------
    wire round_step_done;
    wire should_exit;

    assign round_step_done = at_last_step || (convergence_exit_en_lat && core_convergence);
    assign should_exit     = round_step_done &&
                             (!recurrent_mode_lat || at_last_round ||
                              (convergence_exit_en_lat && core_convergence));

    always @(posedge clk or posedge rst) begin
        if (rst) begin
            operand_state_latched <= 128'd0;
            state_work            <= 128'd0;
            launch_pending        <= 1'b0;
            core_start            <= 1'b0;
            step_idx              <= 3'd0;
            round_idx             <= 8'd0;
            convergence_flag      <= 1'b0;
            busy                  <= 1'b0;
            done                  <= 1'b0;
            convergence_exit_en_lat <= 1'b0;
            recurrent_mode_lat    <= 1'b0;
            recurrent_rounds_lat  <= 8'd0;
        end else begin
            done       <= 1'b0;
            core_start <= 1'b0;

            if (start && !busy) begin
                // Latch the encoder output AND recurrent config once at launch.
                operand_state_latched <= operand_state_seed;
                state_work            <= operand_state_seed;
                launch_pending        <= 1'b1;
                step_idx              <= 3'd0;
                round_idx             <= 8'd0;
                convergence_flag      <= 1'b0;
                busy                  <= 1'b1;
                convergence_exit_en_lat <= (convergence_exit_en === 1'b1) ? 1'b1 : 1'b0;
                recurrent_mode_lat    <= (recurrent_mode    === 1'b1) ? 1'b1 : 1'b0;
                recurrent_rounds_lat  <= (^recurrent_rounds === 1'bx) ? 8'd0 : recurrent_rounds;

            end else if (busy) begin
                if (launch_pending && !core_busy) begin
                    core_start     <= 1'b1;
                    launch_pending <= 1'b0;
                end

                if (core_done) begin
                    // Always advance state_work: it is the forward-propagated
                    // value used both as the next step's input within a round
                    // and as the seeding state for the next recurrent round.
                    state_work       <= core_state_out;
                    convergence_flag <= core_convergence;

                    if (should_exit) begin
                        // ---- Final exit: all rounds done or converged ----
                        busy <= 1'b0;
                        done <= 1'b1;

                    end else if (round_step_done) begin
                        // ---- Round boundary: start a new recurrent round ----
                        // state_work already carries core_state_out above;
                        // the encoder is NOT re-run — state_work is the new
                        // seed, propagated directly into the next round.
                        round_idx      <= round_idx + 8'd1;
                        step_idx       <= 3'd0;
                        launch_pending <= 1'b1;

                    end else begin
                        // ---- Next step within the current round ----
                        step_idx       <= step_idx + 3'd1;
                        launch_pending <= 1'b1;
                    end
                end
            end
        end
    end
endmodule
