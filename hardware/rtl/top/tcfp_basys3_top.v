// TCFP Basys 3 Board Top
// Connects UART <-> command interface <-> 2x2 toroidal array
// Target: Xilinx Artix-7 XC7A35T on Digilent Basys 3
// Clock: 100 MHz, UART: 921600 baud
// Note: XC7A35T (20800 LUTs) fits 4 tiles (2x2) with full iterative cores.
`default_nettype none
module tcfp_basys3_top #(
    parameter CLKS_PER_BIT = 109  // 100MHz / 921600 baud
) (
    input  wire        clk,       // 100 MHz (W5)
    input  wire        btnC,      // Center button = reset (U18)

    // USB-UART bridge
    input  wire        uart_rxd,  // FPGA receives (B18)
    output wire        uart_txd,  // FPGA transmits (A18)

    // LEDs
    output wire [15:0] led
);
    // ---- Reset synchronizer (2-flop) ----
    reg rst_sync_0, rst_sync_1;
    always @(posedge clk) begin
        rst_sync_0 <= btnC;
        rst_sync_1 <= rst_sync_0;
    end
    wire rst = rst_sync_1;

    // ---- UART RX ----
    wire [7:0] rx_data;
    wire       rx_valid, rx_error;

    uart_rx #(.CLKS_PER_BIT(CLKS_PER_BIT)) u_rx (
        .clk       (clk),
        .rst       (rst),
        .rx_serial (uart_rxd),
        .rx_data   (rx_data),
        .rx_valid(rx_valid), .rx_error(rx_error)
    );

    // ---- UART TX ----
    wire [7:0] tx_data;
    wire       tx_start;
    wire       tx_busy;

    uart_tx #(.CLKS_PER_BIT(CLKS_PER_BIT)) u_tx (
        .clk       (clk),
        .rst       (rst),
        .tx_data   (tx_data),
        .tx_start  (tx_start),
        .tx_serial (uart_txd),
        .tx_busy   (tx_busy)
    );

    // ---- Command Interface ----
    wire        array_start;
    wire        array_busy;
    wire        array_done;
    wire        global_converged;
    wire [15:0] step_count;
    wire [15:0] max_global_steps;
    wire [2:0]  opcode;
    wire        micro_mode;
    wire [1:0]  src_a_sel, src_b_sel, dst_sel;
    wire [7:0]  type_tag;
    wire [7:0]  iterations;
    wire signed [31:0] weight_n, weight_s, weight_e, weight_w;
    wire signed [31:0] epsilon;
    wire signed [31:0] sine_amp;
    wire        sine_enable;
    wire [7:0]  sine_phase_step;
    wire signed [31:0] sine_den_min;
    wire [2:0] tanh_enable;
    wire        load_en;
    wire [3:0]  load_row, load_col;
    wire [127:0] load_state;
    wire [3:0]  read_row, read_col;
    wire [127:0] read_state;

    tcfp_cmd_interface u_cmd (
        .clk             (clk),
        .rst             (rst),
        .rx_data         (rx_data),
        .rx_valid(rx_valid), .rx_error(rx_error),
        .tx_data         (tx_data),
        .tx_start        (tx_start),
        .tx_busy         (tx_busy),
        .array_start     (array_start),
        .array_busy      (array_busy),
        .array_done      (array_done),
        .global_converged(global_converged),
        .step_count      (step_count),
        .max_global_steps(max_global_steps),
        .opcode          (opcode),
        .micro_mode      (micro_mode),
        .src_a_sel       (src_a_sel),
        .src_b_sel       (src_b_sel),
        .dst_sel         (dst_sel),
        .type_tag        (type_tag),
        .iterations      (iterations),
        .weight_n        (weight_n),
        .weight_s        (weight_s),
        .weight_e        (weight_e),
        .weight_w        (weight_w),
        .epsilon         (epsilon),
        .sine_amp        (sine_amp),
        .sine_enable     (sine_enable),
        .sine_phase_step (sine_phase_step),
        .sine_den_min    (sine_den_min),
        .tanh_enable     (tanh_enable),
        .load_en         (load_en),
        .load_row        (load_row),
        .load_col        (load_col),
        .load_state      (load_state),
        .read_row        (read_row),
        .read_col        (read_col),
        .read_state      (read_state)
    );

    // ---- 2x2 Toroidal Array ----
    tcfp_toroidal_array #(
        .ROWS(2),
        .COLS(2)
    ) u_array (
        .clk             (clk),
        .rst             (rst),
        .array_start     (array_start),
        .max_global_steps(max_global_steps),
        .weight_n        (weight_n),
        .weight_s        (weight_s),
        .weight_e        (weight_e),
        .weight_w        (weight_w),
        .type_tag        (type_tag),
        .opcode          (opcode),
        .iterations      (iterations),
        .micro_mode      (micro_mode),
        .src_a_sel       (src_a_sel),
        .src_b_sel       (src_b_sel),
        .dst_sel         (dst_sel),
        .sine_enable     (sine_enable),
        .sine_amp        (sine_amp),
        .sine_phase_step (sine_phase_step),
        .sine_den_min    (sine_den_min),
        .epsilon         (epsilon),
        .tanh_enable     (tanh_enable),
        .load_en         (load_en),
        .load_row        (load_row),
        .load_col        (load_col),
        .load_state      (load_state),
        .read_row        (read_row),
        .read_col        (read_col),
        .read_state      (read_state),
        .array_done      (array_done),
        .array_busy      (array_busy),
        .global_converged(global_converged),
        .step_count      (step_count)
    );

    // ---- LED mapping ----
    // [0]    = array_busy
    // [1]    = global_converged
    // [2]    = array_done (sticky in cmd interface)
    // [7:3]  = unused (off)
    // [15:8] = step_count[7:0]
    assign led[0]    = array_busy;
    assign led[1]    = global_converged;
    assign led[2]    = array_done;
    assign led[7:3]  = 5'd0;
    assign led[15:8] = step_count[7:0];

endmodule
`default_nettype wire
