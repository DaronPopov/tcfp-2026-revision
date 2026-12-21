module tcfp_wave_managed_programmed_top #(
    parameter integer TOTAL_SLOTS = 16,
    parameter integer LAUNCH_QUEUE_DEPTH = 8
) (
    input  wire clk,
    input  wire rst,

    input  wire launch_valid,
    input  wire [$clog2(TOTAL_SLOTS)-1:0] launch_size_log2,
    input  wire [2:0] launch_program_steps,
    input  wire [1:0] launch_qos,
    output wire launch_ready,
    output reg  launch_reject,

    input  wire [1:0] arb_policy, // 0: oldest-first, 1: qos priority then oldest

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
    input  wire signed [31:0] epsilon,
    input  wire [127:0] dec_weights,
    input  wire signed [31:0] dec_bias,
    // Per-launch convergence early exit enable (see tcfp_programmed_top).
    // Tie low for classic full-step behaviour.
    input  wire         convergence_exit_en,
    // Per-launch recurrent dispatch — see tcfp_programmed_top for semantics.
    input  wire         recurrent_mode,
    input  wire [7:0]   recurrent_rounds,

    input  wire slot_read_en,
    input  wire [$clog2(TOTAL_SLOTS)-1:0] slot_read_index,
    output reg  slot_read_valid,
    output reg  slot_read_hit,
    output reg  [383:0] slot_read_state_stack,
    output wire [TOTAL_SLOTS-1:0] slot_state_valid_bitmap,

    output reg          dispatch_valid,
    output reg  [7:0]   dispatch_wave_id,
    output reg  [$clog2(TOTAL_SLOTS)-1:0] dispatch_slot_index,
    output reg  [$clog2(TOTAL_SLOTS)-1:0] dispatch_size_log2,
    output reg  [1:0]   dispatch_qos,
    output reg  [31:0]  dispatch_sample_id,
    output reg          alloc_reject,
    output reg          scheduler_error,
    output wire         complete_error,
    output wire [$clog2(TOTAL_SLOTS):0] debug_free_slots,
    output wire [$clog2(TOTAL_SLOTS):0] debug_fl_bitmap,
    output wire [$clog2(LAUNCH_QUEUE_DEPTH+1)-1:0] debug_queue_occupancy,

    output wire [7:0]   active_wave_id,
    output wire [$clog2(TOTAL_SLOTS)-1:0] active_slot_index,
    output wire [383:0] state_stack_out,
    output wire signed [31:0] ext_out,
    output wire         convergence_flag,
    output wire         busy,
    output wire         done
);
    localparam integer SLOT_BITS = $clog2(TOTAL_SLOTS);
    localparam integer QUEUE_BITS = $clog2(LAUNCH_QUEUE_DEPTH);
    localparam integer MAX_ALLOC_CLASS = SLOT_BITS;

    // Queue metadata
    reg [LAUNCH_QUEUE_DEPTH-1:0] queue_valid;
    reg [QUEUE_BITS-1:0] queue_rank [0:LAUNCH_QUEUE_DEPTH-1];
    reg [1:0] queue_qos [0:LAUNCH_QUEUE_DEPTH-1];
    reg [SLOT_BITS-1:0] queue_size [0:LAUNCH_QUEUE_DEPTH-1];
    reg [2:0] queue_steps [0:LAUNCH_QUEUE_DEPTH-1];

    // Queue payload
    reg [63:0]  queue_raw_data_in [0:LAUNCH_QUEUE_DEPTH-1];
    reg [7:0]   queue_type_tag [0:LAUNCH_QUEUE_DEPTH-1];
    reg [7:0]   queue_adapter_id [0:LAUNCH_QUEUE_DEPTH-1];
    reg [7:0]   queue_flags [0:LAUNCH_QUEUE_DEPTH-1];
    reg [31:0]  queue_sample_id [0:LAUNCH_QUEUE_DEPTH-1];
    reg [31:0]  queue_sequence_id [0:LAUNCH_QUEUE_DEPTH-1];
    reg [255:0] queue_enc_weights [0:LAUNCH_QUEUE_DEPTH-1];
    reg [127:0] queue_enc_biases [0:LAUNCH_QUEUE_DEPTH-1];
    reg [31:0]  queue_kernel_ctrl_word0 [0:LAUNCH_QUEUE_DEPTH-1];
    reg [31:0]  queue_kernel_ctrl_word1 [0:LAUNCH_QUEUE_DEPTH-1];
    reg [31:0]  queue_kernel_ctrl_word2 [0:LAUNCH_QUEUE_DEPTH-1];
    reg [31:0]  queue_kernel_ctrl_word3 [0:LAUNCH_QUEUE_DEPTH-1];
    reg signed [31:0] queue_epsilon [0:LAUNCH_QUEUE_DEPTH-1];
    reg [127:0] queue_dec_weights [0:LAUNCH_QUEUE_DEPTH-1];
    reg signed [31:0] queue_dec_bias [0:LAUNCH_QUEUE_DEPTH-1];
    reg               queue_conv_exit_en  [0:LAUNCH_QUEUE_DEPTH-1];
    reg               queue_recurrent_mode   [0:LAUNCH_QUEUE_DEPTH-1];
    reg [7:0]         queue_recurrent_rounds [0:LAUNCH_QUEUE_DEPTH-1];

    integer younger;

    // Queue selection wires
    reg queue_first_free_valid;
    reg [QUEUE_BITS-1:0] queue_first_free_idx;
    reg queue_sel_valid;
    reg [QUEUE_BITS-1:0] queue_sel_idx;
    reg [QUEUE_BITS-1:0] queue_sel_rank;
    reg [1:0] queue_sel_qos;
    reg [$clog2(LAUNCH_QUEUE_DEPTH+1)-1:0] queue_occupancy_comb;

    wire queue_enqueue_fire;
    wire launch_size_valid;

    // Controller launch path
    reg ctrl_launch_valid_r;
    reg [SLOT_BITS-1:0] ctrl_launch_size_r;
    reg [2:0] ctrl_launch_steps_r;

    wire ctrl_launch_ready;
    wire ctrl_dispatch_valid;
    wire [7:0] ctrl_dispatch_wave_id;
    wire [SLOT_BITS-1:0] ctrl_dispatch_slot_index;
    wire [SLOT_BITS-1:0] ctrl_dispatch_size_log2;
    wire [2:0] ctrl_dispatch_program_steps;
    wire ctrl_alloc_reject;
    wire ctrl_complete_error;

    reg alloc_inflight;
    reg [QUEUE_BITS-1:0] alloc_queue_idx;
    reg [1:0] alloc_qos;
    reg [31:0] alloc_sample_id;

    // Programmed core launch regs
    reg core_start;

    reg [63:0]  run_raw_data_in;
    reg [7:0]   run_type_tag;
    reg [7:0]   run_adapter_id;
    reg [7:0]   run_flags;
    reg [31:0]  run_sample_id;
    reg [31:0]  run_sequence_id;
    reg [255:0] run_enc_weights;
    reg [127:0] run_enc_biases;
    reg [31:0]  run_kernel_ctrl_word0;
    reg [31:0]  run_kernel_ctrl_word1;
    reg [31:0]  run_kernel_ctrl_word2;
    reg [31:0]  run_kernel_ctrl_word3;
    reg [2:0]   run_program_steps;
    reg signed [31:0] run_epsilon;
    reg [127:0] run_dec_weights;
    reg signed [31:0] run_dec_bias;
    reg               run_conv_exit_en;
    reg               run_recurrent_mode;
    reg [7:0]         run_recurrent_rounds;

    reg [7:0] active_wave_id_r;
    reg [SLOT_BITS-1:0] active_slot_index_r;
    reg [SLOT_BITS-1:0] active_size_log2_r;

    // Per-slot persistent state memory
    reg [383:0] slot_state_mem [0:TOTAL_SLOTS-1];
    reg [TOTAL_SLOTS-1:0] slot_state_valid;
    reg slot_read_pending;
    reg [SLOT_BITS-1:0] slot_read_req_idx;

    wire core_done;
    wire core_busy;
    reg core_active;

    integer i, scan;
    integer cnt;

    // Ranks are the number of live entries older than this request.
    wire retiring = ctrl_dispatch_valid && alloc_inflight && queue_valid[alloc_queue_idx];
    assign launch_size_valid = (launch_size_log2 <= MAX_ALLOC_CLASS[SLOT_BITS-1:0]);
    assign launch_ready = queue_first_free_valid;
    assign queue_enqueue_fire = launch_valid && launch_ready && launch_size_valid;
    assign debug_queue_occupancy = queue_occupancy_comb;

    assign complete_error = ctrl_complete_error;

    assign active_wave_id = active_wave_id_r;
    assign active_slot_index = active_slot_index_r;
    assign busy = core_busy;
    assign done = core_done;
    assign slot_state_valid_bitmap = slot_state_valid;

    // Queue search + arbitration selection
    always @* begin
        queue_first_free_valid = 1'b0;
        queue_first_free_idx = {QUEUE_BITS{1'b0}};
        queue_sel_valid = 1'b0;
        queue_sel_idx = {QUEUE_BITS{1'b0}};
        queue_sel_rank = {QUEUE_BITS{1'b1}};
        queue_sel_qos = 2'b00;
        queue_occupancy_comb = {($clog2(LAUNCH_QUEUE_DEPTH+1)){1'b0}};

        for (scan = 0; scan < LAUNCH_QUEUE_DEPTH; scan = scan + 1) begin
            if (queue_valid[scan]) begin
                queue_occupancy_comb = queue_occupancy_comb + {{($clog2(LAUNCH_QUEUE_DEPTH+1)-1){1'b0}}, 1'b1};
            end
            if (!queue_valid[scan] && !queue_first_free_valid) begin
                queue_first_free_valid = 1'b1;
                queue_first_free_idx = scan[QUEUE_BITS-1:0];
            end
        end

        for (scan = 0; scan < LAUNCH_QUEUE_DEPTH; scan = scan + 1) begin
            if (queue_valid[scan]) begin
                if (!queue_sel_valid) begin
                    queue_sel_valid = 1'b1;
                    queue_sel_idx = scan[QUEUE_BITS-1:0];
                    queue_sel_rank = queue_rank[scan];
                    queue_sel_qos = queue_qos[scan];
                end else if (arb_policy == 2'b01) begin
                    if (queue_qos[scan] > queue_sel_qos) begin
                        queue_sel_idx = scan[QUEUE_BITS-1:0];
                        queue_sel_rank = queue_rank[scan];
                        queue_sel_qos = queue_qos[scan];
                    end else if ((queue_qos[scan] == queue_sel_qos) && (queue_rank[scan] < queue_sel_rank)) begin
                        queue_sel_idx = scan[QUEUE_BITS-1:0];
                        queue_sel_rank = queue_rank[scan];
                        queue_sel_qos = queue_qos[scan];
                    end
                end else begin
                    if (queue_rank[scan] < queue_sel_rank) begin
                        queue_sel_idx = scan[QUEUE_BITS-1:0];
                        queue_sel_rank = queue_rank[scan];
                        queue_sel_qos = queue_qos[scan];
                    end
                end
            end
        end
    end

    tcfp_wave_tlsf_controller #(
        .TOTAL_SLOTS(TOTAL_SLOTS)
    ) u_wave_ctrl (
        .clk(clk),
        .rst(rst),
        .launch_valid(ctrl_launch_valid_r),
        .launch_size_log2(ctrl_launch_size_r),
        .launch_program_steps(ctrl_launch_steps_r),
        .launch_ready(ctrl_launch_ready),
        .dispatch_valid(ctrl_dispatch_valid),
        .dispatch_wave_id(ctrl_dispatch_wave_id),
        .dispatch_slot_index(ctrl_dispatch_slot_index),
        .dispatch_size_log2(ctrl_dispatch_size_log2),
        .dispatch_program_steps(ctrl_dispatch_program_steps),
        .alloc_reject(ctrl_alloc_reject),
        .complete_valid(core_done),
        .complete_slot_index(active_slot_index_r),
        .complete_size_log2(active_size_log2_r),
        .complete_error(ctrl_complete_error),
        .debug_free_slots(debug_free_slots),
        .debug_fl_bitmap(debug_fl_bitmap)
    );

    tcfp_programmed_top u_programmed_top (
        .clk(clk),
        .rst(rst),
        .start(core_start),
        .raw_data_in(run_raw_data_in),
        .type_tag(run_type_tag),
        .adapter_id(run_adapter_id),
        .flags(run_flags),
        .sample_id(run_sample_id),
        .sequence_id(run_sequence_id),
        .enc_weights(run_enc_weights),
        .enc_biases(run_enc_biases),
        .kernel_ctrl_word0(run_kernel_ctrl_word0),
        .kernel_ctrl_word1(run_kernel_ctrl_word1),
        .kernel_ctrl_word2(run_kernel_ctrl_word2),
        .kernel_ctrl_word3(run_kernel_ctrl_word3),
        .program_steps(run_program_steps),
        .epsilon(run_epsilon),
        .dec_weights(run_dec_weights),
        .dec_bias(run_dec_bias),
        .convergence_exit_en(run_conv_exit_en),
        .recurrent_mode(run_recurrent_mode),
        .recurrent_rounds(run_recurrent_rounds),
        .state_stack_out(state_stack_out),
        .ext_out(ext_out),
        .convergence_flag(convergence_flag),
        .busy(core_busy),
        .done(core_done)
    );

    always @(posedge clk or posedge rst) begin
        if (rst) begin
            queue_valid <= {LAUNCH_QUEUE_DEPTH{1'b0}};

            ctrl_launch_valid_r <= 1'b0;
            ctrl_launch_size_r <= {SLOT_BITS{1'b0}};
            ctrl_launch_steps_r <= 3'd0;
            alloc_inflight <= 1'b0;
            alloc_queue_idx <= {QUEUE_BITS{1'b0}};
            alloc_qos <= 2'b00;
            alloc_sample_id <= 32'd0;

            core_start <= 1'b0;
            launch_reject <= 1'b0;
            scheduler_error <= 1'b0;
            core_active <= 1'b0;

            run_raw_data_in <= 64'd0;
            run_type_tag <= 8'd0;
            run_adapter_id <= 8'd0;
            run_flags <= 8'd0;
            run_sample_id <= 32'd0;
            run_sequence_id <= 32'd0;
            run_enc_weights <= 256'd0;
            run_enc_biases <= 128'd0;
            run_kernel_ctrl_word0 <= 32'd0;
            run_kernel_ctrl_word1 <= 32'd0;
            run_kernel_ctrl_word2 <= 32'd0;
            run_kernel_ctrl_word3 <= 32'd0;
            run_program_steps <= 3'd0;
            run_epsilon <= 32'sd0;
            run_dec_weights <= 128'd0;
            run_dec_bias         <= 32'sd0;
            run_conv_exit_en     <= 1'b0;
            run_recurrent_mode   <= 1'b0;
            run_recurrent_rounds <= 8'd0;

            active_wave_id_r <= 8'd0;
            active_slot_index_r <= {SLOT_BITS{1'b0}};
            active_size_log2_r <= {SLOT_BITS{1'b0}};
            dispatch_valid <= 1'b0;
            dispatch_wave_id <= 8'd0;
            dispatch_slot_index <= {SLOT_BITS{1'b0}};
            dispatch_size_log2 <= {SLOT_BITS{1'b0}};
            alloc_reject <= 1'b0;

            slot_state_valid <= {TOTAL_SLOTS{1'b0}};
            slot_read_pending <= 1'b0;
            slot_read_req_idx <= {SLOT_BITS{1'b0}};
            slot_read_valid <= 1'b0;
            slot_read_hit <= 1'b0;
            slot_read_state_stack <= 384'd0;
            dispatch_qos <= 2'b00;
            dispatch_sample_id <= 32'd0;

            for (i = 0; i < LAUNCH_QUEUE_DEPTH; i = i + 1) begin
                queue_rank[i] <= 16'd0;
                queue_qos[i] <= 2'd0;
                queue_size[i] <= {SLOT_BITS{1'b0}};
                queue_steps[i] <= 3'd0;
                queue_raw_data_in[i] <= 64'd0;
                queue_type_tag[i] <= 8'd0;
                queue_adapter_id[i] <= 8'd0;
                queue_flags[i] <= 8'd0;
                queue_sample_id[i] <= 32'd0;
                queue_sequence_id[i] <= 32'd0;
                queue_enc_weights[i] <= 256'd0;
                queue_enc_biases[i] <= 128'd0;
                queue_kernel_ctrl_word0[i] <= 32'd0;
                queue_kernel_ctrl_word1[i] <= 32'd0;
                queue_kernel_ctrl_word2[i] <= 32'd0;
                queue_kernel_ctrl_word3[i] <= 32'd0;
                queue_epsilon[i]           <= 32'sd0;
                queue_dec_weights[i]       <= 128'd0;
                queue_dec_bias[i]          <= 32'sd0;
                queue_conv_exit_en[i]      <= 1'b0;
                queue_recurrent_mode[i]    <= 1'b0;
                queue_recurrent_rounds[i]  <= 8'd0;
            end

            for (cnt = 0; cnt < TOTAL_SLOTS; cnt = cnt + 1) begin
                slot_state_mem[cnt] <= 384'd0;
            end
        end else begin
            ctrl_launch_valid_r <= 1'b0;
            core_start <= 1'b0;
            launch_reject <= 1'b0;
            slot_read_valid <= 1'b0;
            slot_read_hit <= 1'b0;
            dispatch_valid <= 1'b0;
            alloc_reject <= 1'b0;

            // One-cycle readback response: request at N, response pulse at N+1.
            if (slot_read_pending) begin
                slot_read_state_stack <= slot_state_mem[slot_read_req_idx];
                slot_read_hit <= slot_state_valid[slot_read_req_idx];
                slot_read_valid <= 1'b1;
            end
            slot_read_pending <= slot_read_en;
            if (slot_read_en) begin
                slot_read_req_idx <= slot_read_index;
            end

            // Enqueue launch requests into queue
            if (launch_valid && launch_ready && !launch_size_valid) begin
                launch_reject <= 1'b1;
            end else if (queue_enqueue_fire) begin
                queue_valid[queue_first_free_idx] <= 1'b1;
                queue_rank[queue_first_free_idx] <= queue_occupancy_comb - retiring;
                queue_qos[queue_first_free_idx] <= launch_qos;
                queue_size[queue_first_free_idx] <= launch_size_log2;
                queue_steps[queue_first_free_idx] <= launch_program_steps;

                queue_raw_data_in[queue_first_free_idx] <= raw_data_in;
                queue_type_tag[queue_first_free_idx] <= type_tag;
                queue_adapter_id[queue_first_free_idx] <= adapter_id;
                queue_flags[queue_first_free_idx] <= flags;
                queue_sample_id[queue_first_free_idx] <= sample_id;
                queue_sequence_id[queue_first_free_idx] <= sequence_id;
                queue_enc_weights[queue_first_free_idx] <= enc_weights;
                queue_enc_biases[queue_first_free_idx] <= enc_biases;
                queue_kernel_ctrl_word0[queue_first_free_idx] <= kernel_ctrl_word0;
                queue_kernel_ctrl_word1[queue_first_free_idx] <= kernel_ctrl_word1;
                queue_kernel_ctrl_word2[queue_first_free_idx] <= kernel_ctrl_word2;
                queue_kernel_ctrl_word3[queue_first_free_idx] <= kernel_ctrl_word3;
                queue_epsilon[queue_first_free_idx] <= epsilon;
                queue_dec_weights[queue_first_free_idx]    <= dec_weights;
                queue_dec_bias[queue_first_free_idx]        <= dec_bias;
                queue_conv_exit_en[queue_first_free_idx]   <= convergence_exit_en;
                queue_recurrent_mode[queue_first_free_idx]   <= recurrent_mode;
                queue_recurrent_rounds[queue_first_free_idx] <= recurrent_rounds;

            end

            // Dispatch scheduler: one queued wave at a time into allocator/controller when core is idle.
            if (!core_active && !alloc_inflight && queue_sel_valid && ctrl_launch_ready) begin
                ctrl_launch_valid_r <= 1'b1;
                ctrl_launch_size_r <= queue_size[queue_sel_idx];
                ctrl_launch_steps_r <= queue_steps[queue_sel_idx];
                alloc_inflight <= 1'b1;
                alloc_queue_idx <= queue_sel_idx;
                alloc_qos <= queue_qos[queue_sel_idx];
                alloc_sample_id <= queue_sample_id[queue_sel_idx];
            end

            if (ctrl_dispatch_valid) begin
                if (alloc_inflight && queue_valid[alloc_queue_idx]) begin
                    // Launch selected queued payload into programmed core.
                    run_raw_data_in <= queue_raw_data_in[alloc_queue_idx];
                    run_type_tag <= queue_type_tag[alloc_queue_idx];
                    run_adapter_id <= queue_adapter_id[alloc_queue_idx];
                    run_flags <= queue_flags[alloc_queue_idx];
                    run_sample_id <= queue_sample_id[alloc_queue_idx];
                    run_sequence_id <= queue_sequence_id[alloc_queue_idx];
                    run_enc_weights <= queue_enc_weights[alloc_queue_idx];
                    run_enc_biases <= queue_enc_biases[alloc_queue_idx];
                    run_kernel_ctrl_word0 <= queue_kernel_ctrl_word0[alloc_queue_idx];
                    run_kernel_ctrl_word1 <= queue_kernel_ctrl_word1[alloc_queue_idx];
                    run_kernel_ctrl_word2 <= queue_kernel_ctrl_word2[alloc_queue_idx];
                    run_kernel_ctrl_word3 <= queue_kernel_ctrl_word3[alloc_queue_idx];
                    run_program_steps <= ctrl_dispatch_program_steps;
                    run_epsilon <= queue_epsilon[alloc_queue_idx];
                    run_dec_weights      <= queue_dec_weights[alloc_queue_idx];
                    run_dec_bias         <= queue_dec_bias[alloc_queue_idx];
                    run_conv_exit_en     <= queue_conv_exit_en[alloc_queue_idx];
                    run_recurrent_mode   <= queue_recurrent_mode[alloc_queue_idx];
                    run_recurrent_rounds <= queue_recurrent_rounds[alloc_queue_idx];

                    active_wave_id_r <= ctrl_dispatch_wave_id;
                    active_slot_index_r <= ctrl_dispatch_slot_index;
                    active_size_log2_r <= ctrl_dispatch_size_log2;
                    dispatch_valid <= 1'b1;
                    dispatch_wave_id <= ctrl_dispatch_wave_id;
                    dispatch_slot_index <= ctrl_dispatch_slot_index;
                    dispatch_size_log2 <= ctrl_dispatch_size_log2;
                    dispatch_qos <= alloc_qos;
                    dispatch_sample_id <= alloc_sample_id;

                    queue_valid[alloc_queue_idx] <= 1'b0;
                    // Only previously occupied entries participate, so a
                    // concurrent enqueue receives exactly the new tail rank.
                    for (younger=0; younger<LAUNCH_QUEUE_DEPTH; younger=younger+1)
                        if (queue_valid[younger] &&
                            queue_rank[younger] > queue_rank[alloc_queue_idx])
                            queue_rank[younger] <= queue_rank[younger] - 1'b1;
                    core_start <= 1'b1;
                    core_active <= 1'b1;
                end else begin
                    scheduler_error <= 1'b1;
                end
                alloc_inflight <= 1'b0;
            end else if (ctrl_alloc_reject) begin
                // Keep queued request for retry on later cycles.
                alloc_inflight <= 1'b0;
                alloc_reject <= 1'b1;
            end

            if (core_done) begin
                slot_state_mem[active_slot_index_r] <= state_stack_out;
                slot_state_valid[active_slot_index_r] <= 1'b1;
                core_active <= 1'b0;
            end
        end
    end
endmodule
