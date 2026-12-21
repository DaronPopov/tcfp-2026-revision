module tcfp_core_tile (
    input wire keep_field,
    input  wire        clk,
    input  wire        rst,
    // Coupling from neighbor fabric
    input  wire signed [31:0] coupling_in,
    // Host load interface
    input  wire        load_en,
    input  wire [127:0] load_state,
    // Global step control
    input  wire        step_start,
    // Shared core configuration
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
    // Coupling control
    input  wire        coupling_active,
    // Outputs
    output wire signed [31:0] phase_out,
    output wire [127:0] state_out,
    output wire        convergence_flag,
    output wire        busy,
    output wire        done
);
    // Per-tile state register
    reg [127:0] tile_state;

    // Inject coupling into the state's coupling lane [95:64]
    // State layout: [127:96]=bias, [95:64]=coupling, [63:32]=field, [31:0]=phase
    // If coupling_active is low, we preserve the existing lane value (e.g. for micro-op registers).
    wire [127:0] state_with_coupling;
    assign state_with_coupling = {tile_state[127:96], 
                                  coupling_active ? coupling_in : tile_state[95:64],
                                  tile_state[63:32],  tile_state[31:0]};

    // Phase output for neighbor coupling reads
    assign phase_out = tile_state[31:0];
    assign state_out = tile_state;

    wire [127:0] core_state_out;
    wire core_convergence;
    wire core_busy;
    wire core_done;

    tcfp_iterative_core u_core (
        .clk(clk),
        .rst(rst),
        .start(step_start),
        .state_in(state_with_coupling),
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

    assign busy = core_busy;
    assign done = core_done;
    assign convergence_flag = core_convergence;

    // Tile state register: updated by host load or core completion
    always @(posedge clk or posedge rst) begin
        if (rst) begin
            tile_state <= 128'd0;
        end else if (load_en && !core_busy) begin
            tile_state <= load_state;
        end else if (core_done) begin
            tile_state[127:64] <= core_state_out[127:64];
            if (!keep_field) tile_state[63:32] <= core_state_out[63:32];
            tile_state[31:0] <= core_state_out[31:0];
        end
    end
endmodule
