module tcfp_toroidal_array #(
    parameter ROWS = 2,
    parameter COLS = 2
) (
    output wire [3:0] taps, output wire fire,
    input  wire        clk,
    input  wire        rst,

    // --- Global control ---
    input  wire        array_start,
    input  wire [15:0] max_global_steps,

    // --- Coupling weights (shared, all cores) ---
    input  wire signed [31:0] weight_n,
    input  wire signed [31:0] weight_s,
    input  wire signed [31:0] weight_e,
    input  wire signed [31:0] weight_w,

    // --- Core configuration (shared, all cores) ---
    input  wire [7:0]  type_tag,
    input  wire [2:0]  opcode,
    input  wire [7:0]  iterations,
    input  wire        micro_mode,
    input  wire [1:0]  src_a_sel,
    input  wire [1:0]  src_b_sel,
    input  wire [1:0]  dst_sel,
    input  wire        sine_enable,
    input  wire signed [31:0] sine_amp,
    input  wire [7:0]  sine_phase_step,
    input  wire signed [31:0] sine_den_min,
    input  wire signed [31:0] epsilon,
    input  wire [2:0]  tanh_enable,

    // --- State load interface (write one core at a time) ---
    input  wire        load_en,
    input  wire [3:0]  load_row,
    input  wire [3:0]  load_col,
    input  wire [127:0] load_state,

    // --- State readback interface (combinational) ---
    input  wire [3:0]  read_row,
    input  wire [3:0]  read_col,
    output reg  [127:0] read_state,

    // --- Status outputs ---
    output reg         array_done,
    output reg         array_busy,
    output reg         global_converged,
    output reg  [15:0] step_count
);
    localparam NUM_CORES = ROWS * COLS;

    // FSM states
    localparam S_IDLE   = 3'd0;
    localparam S_COUPLE = 3'd1;  // Compute coupling (6 cycles after acceptance)
    localparam S_RUN    = 3'd2;  // Cores iterating
    localparam S_CHECK  = 3'd3;  // Convergence check
    localparam S_DONE   = 3'd4;

    reg [2:0] fsm_state;
    reg step_start;
    reg couple_start;

    // Per-tile signal arrays (flat, indexed by row*COLS+col)
    wire signed [31:0] tile_phase     [0:NUM_CORES-1];
    wire [127:0]       tile_state_out [0:NUM_CORES-1];
    wire               tile_converged [0:NUM_CORES-1];
    wire               tile_busy      [0:NUM_CORES-1];
    wire               tile_done      [0:NUM_CORES-1];
    wire signed [31:0] coupling_val   [0:NUM_CORES-1];
    wire               couple_done_arr[0:NUM_CORES-1];

    // Registered phase snapshot — breaks long cross-tile combinational paths.
    // Coupling units see phase values from the previous clock edge.
    // One cycle of latency on the coupling path, invisible to iterative relaxation.
    reg signed [31:0] tile_phase_reg [0:NUM_CORES-1];
    // All four consumers use the same function and snapshot epoch.
    // Compute it once per source before the existing register boundary.
    genvar pi;
    generate for (pi=0; pi<NUM_CORES; pi=pi+1) begin : phase_snapshot
        wire signed [31:0] nonlinear;
        q16_16_tanh_lut u_transfer (.x(tile_phase[pi]), .y(nonlinear));
        always @(posedge clk)
            tile_phase_reg[pi] <= tanh_enable[0] ? nonlinear : tile_phase[pi];
    end endgenerate

    // Load/read address decode
    wire [7:0] load_idx;
    wire [7:0] read_idx;
    wire       load_allowed;
    assign load_idx    = load_row * COLS + load_col;
    assign read_idx    = read_row * COLS + read_col;
    assign load_allowed = load_en && !array_busy && load_row < ROWS && load_col < COLS;

    // Determine if toroidal coupling is active. In legacy mode (!micro_mode) it is
    // mandatory. In micro-mode, we only activate it if any of the weights are non-zero.
    // This allows the coupling lane to be used as a general-purpose register when
    // toroidal logic is unused.
    wire weights_non_zero;
    assign weights_non_zero = (weight_n != 32'sd0) || (weight_s != 32'sd0) || 
                              (weight_e != 32'sd0) || (weight_w != 32'sd0);
    wire coupling_active;
    assign coupling_active = !micro_mode || weights_non_zero;

    // All-done, all-converged, all-couple-done detection
    // Done can precede other tiles by many cycles. Tile convergence holds
    // through CHECK; the final pulse commits on the RUN -> CHECK edge.
    reg [NUM_CORES-1:0] completed;
    wire [NUM_CORES-1:0] pulses;
    genvar site;
    generate for (site=0; site<NUM_CORES; site=site+1) begin : completion
        assign pulses[site] = tile_done[site];
    end endgenerate
    always @(posedge clk)
        if (rst || fsm_state != S_RUN) completed <= 0;
        else completed <= completed | pulses;
    assign taps=pulses; assign fire=step_start;
    wire all_done = &(completed | pulses);
    reg all_converged;
    reg all_couple_done;
    integer di;
    always @* begin
        all_converged   = 1'b1;
        all_couple_done = 1'b1;
        for (di = 0; di < NUM_CORES; di = di + 1) begin
            all_converged   = all_converged   & tile_converged[di];
            all_couple_done = all_couple_done & couple_done_arr[di];
        end
    end

    // Readback mux
    integer ri;
    always @* begin
        read_state = 128'd0;
        for (ri = 0; ri < NUM_CORES; ri = ri + 1) begin
            if (read_row < ROWS && read_col < COLS && read_idx == ri[7:0])
                read_state = tile_state_out[ri];
        end
    end

    // =========================================================================
    // Generate NxM toroidal grid
    // =========================================================================
    genvar r, c;
    generate
        for (r = 0; r < ROWS; r = r + 1) begin : gen_row
            for (c = 0; c < COLS; c = c + 1) begin : gen_col
                localparam IDX   = r * COLS + c;
                localparam N_IDX = ((r + ROWS - 1) % ROWS) * COLS + c;
                localparam S_IDX = ((r + 1) % ROWS) * COLS + c;
                localparam E_IDX = r * COLS + ((c + 1) % COLS);
                localparam W_IDX = r * COLS + ((c + COLS - 1) % COLS);

                tcfp_coupling_unit #(.SOURCE_TANH(1)) u_coupling (
                    .clk         (clk),
                    .rst         (rst),
                    .start       (couple_start),
                    .phase_n     (tile_phase_reg[N_IDX]),
                    .phase_s     (tile_phase_reg[S_IDX]),
                    .phase_e     (tile_phase_reg[E_IDX]),
                    .phase_w     (tile_phase_reg[W_IDX]),
                    .weight_n    (weight_n),
                    .weight_s    (weight_s),
                    .weight_e    (weight_e),
                    .weight_w    (weight_w),
                    .tanh_enable (|tanh_enable[1:0]),
                    .coupling_accum(coupling_val[IDX]),
                    .done        (couple_done_arr[IDX])
                );

                tcfp_core_tile u_tile (
                    .keep_field(tanh_enable[2] && !micro_mode && !sine_enable && type_tag==0 && opcode==2 && iterations==1 && src_a_sel==0 && src_b_sel==1 && dst_sel==0),
                    .clk            (clk),
                    .rst            (rst),
                    .coupling_in    (coupling_val[IDX]),
                    .load_en        (load_allowed && (load_idx == IDX[7:0])),
                    .load_state     (load_state),
                    .step_start     (step_start),
                    .type_tag       (type_tag),
                    .opcode         (opcode),
                    .iterations     (iterations),
                    .micro_mode     (micro_mode),
                    .src_a_sel      (src_a_sel),
                    .src_b_sel      (src_b_sel),
                    .dst_sel        (dst_sel),
                    .sine_enable    (sine_enable),
                    .sine_amp       (sine_amp),
                    .sine_phase_step(sine_phase_step),
                    .sine_den_min   (sine_den_min),
                    .epsilon        (epsilon),
                    .coupling_active(coupling_active),
                    .phase_out      (tile_phase[IDX]),
                    .state_out      (tile_state_out[IDX]),
                    .convergence_flag(tile_converged[IDX]),
                    .busy           (tile_busy[IDX]),
                    .done           (tile_done[IDX])
                );
            end
        end
    endgenerate

    // =========================================================================
    // Global relaxation FSM
    // =========================================================================
    //
    // IDLE ──start──> COUPLE ──couple_done──> RUN ──all_done──> CHECK
    //                   ^                                         │
    //                   └───────── not converged ─────────────────┘
    //                                                             │
    //                                          converged or max──> DONE ──> IDLE
    //
    // Synchronous reset: removes async recovery/removal violations from FSM
    // register bank.  The top-level reset synchroniser ensures rst is already
    // synchronous at this point.
    always @(posedge clk) begin
        if (rst) begin
            fsm_state        <= S_IDLE;
            step_start       <= 1'b0;
            couple_start     <= 1'b0;
            step_count       <= 16'd0;
            array_done       <= 1'b0;
            array_busy       <= 1'b0;
            global_converged <= 1'b0;
        end else begin
            step_start   <= 1'b0;
            couple_start <= 1'b0;
            array_done   <= 1'b0;

            case (fsm_state)
                S_IDLE: begin
                    if (array_start) begin
                        step_count       <= 16'd0;
                        global_converged <= 1'b0;
                        array_busy       <= 1'b1;
                        couple_start     <= 1'b1;
                        fsm_state        <= S_COUPLE;
                    end
                end

                S_COUPLE: begin
                    if (all_couple_done) begin
                        step_start <= 1'b1;
                        fsm_state  <= S_RUN;
                    end
                end

                S_RUN: begin
                    if (all_done) begin
                        step_count <= step_count + 16'd1;
                        fsm_state  <= S_CHECK;
                    end
                end

                S_CHECK: begin
                    if (all_converged || step_count >= max_global_steps) begin
                        global_converged <= all_converged;
                        array_done       <= 1'b1;
                        array_busy       <= 1'b0;
                        fsm_state        <= S_DONE;
                    end else begin
                        couple_start <= 1'b1;
                        fsm_state    <= S_COUPLE;
                    end
                end

                S_DONE: begin
                    fsm_state <= S_IDLE;
                end

                default: fsm_state <= S_IDLE;
            endcase
        end
    end
endmodule
