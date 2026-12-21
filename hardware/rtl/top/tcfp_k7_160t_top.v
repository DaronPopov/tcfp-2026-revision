// TCFP Kintex-7 160T Top — 4x8 = 32 tile experiment
// No physical board — synthesis/implementation target only
// Part: xc7k160tffg676-1  DSPs: 600  LUTs: 101,400
// 4x8 = 32 tiles x ~14 DSPs = 448 DSPs = 74.7% utilization
// Kintex-7 has faster fabric than Artix-7 — targeting 95-100 MHz
`default_nettype none
module tcfp_k7_160t_top #(
    parameter CLKS_PER_BIT = 109
) (
    input  wire        clk,
    input  wire        btnC,
    input  wire        uart_rxd,
    output wire        uart_txd,
    output wire [15:0] led
);
    reg rst_sync_0, rst_sync_1;
    always @(posedge clk) begin
        rst_sync_0 <= btnC;
        rst_sync_1 <= rst_sync_0;
    end
    wire rst = rst_sync_1;

    wire [7:0] rx_data;
    wire       rx_valid, rx_error;
    uart_rx #(.CLKS_PER_BIT(CLKS_PER_BIT)) u_rx (
        .clk(clk), .rst(rst),
        .rx_serial(uart_rxd), .rx_data(rx_data), .rx_valid(rx_valid), .rx_error(rx_error)
    );

    wire [7:0] tx_data;
    wire       tx_start, tx_busy;
    uart_tx #(.CLKS_PER_BIT(CLKS_PER_BIT)) u_tx (
        .clk(clk), .rst(rst),
        .tx_data(tx_data), .tx_start(tx_start),
        .tx_serial(uart_txd), .tx_busy(tx_busy)
    );

    wire        array_start, array_busy, array_done, global_converged;
    wire [15:0] step_count, max_global_steps;
    wire [2:0]  opcode;
    wire        micro_mode;
    wire [1:0]  src_a_sel, src_b_sel, dst_sel;
    wire [7:0]  type_tag, iterations;
    wire signed [31:0] weight_n, weight_s, weight_e, weight_w;
    wire signed [31:0] epsilon, sine_amp, sine_den_min;
    wire        sine_enable, load_en;
    wire [2:0] tanh_enable;
    wire [7:0]  sine_phase_step;
    wire [3:0]  load_row, load_col, read_row, read_col;
    wire [127:0] load_state, read_state;

    tcfp_cmd_interface u_cmd (
        .clk(clk), .rst(rst),
        .rx_data(rx_data), .rx_valid(rx_valid), .rx_error(rx_error),
        .tx_data(tx_data), .tx_start(tx_start), .tx_busy(tx_busy),
        .array_start(array_start), .array_busy(array_busy),
        .array_done(array_done), .global_converged(global_converged),
        .step_count(step_count), .max_global_steps(max_global_steps),
        .opcode(opcode), .micro_mode(micro_mode),
        .src_a_sel(src_a_sel), .src_b_sel(src_b_sel), .dst_sel(dst_sel),
        .type_tag(type_tag), .iterations(iterations),
        .weight_n(weight_n), .weight_s(weight_s),
        .weight_e(weight_e), .weight_w(weight_w),
        .epsilon(epsilon), .sine_amp(sine_amp),
        .sine_enable(sine_enable), .sine_phase_step(sine_phase_step),
        .sine_den_min(sine_den_min), .tanh_enable(tanh_enable),
        .load_en(load_en), .load_row(load_row), .load_col(load_col),
        .load_state(load_state), .read_row(read_row), .read_col(read_col),
        .read_state(read_state)
    );

    // 4x8 toroidal array — ~75% DSP utilization on xc7k160t
    tcfp_toroidal_array #(
        .ROWS(4),
        .COLS(8)
    ) u_array (
        .clk(clk), .rst(rst),
        .array_start(array_start), .max_global_steps(max_global_steps),
        .weight_n(weight_n), .weight_s(weight_s),
        .weight_e(weight_e), .weight_w(weight_w),
        .type_tag(type_tag), .opcode(opcode),
        .iterations(iterations), .micro_mode(micro_mode),
        .src_a_sel(src_a_sel), .src_b_sel(src_b_sel), .dst_sel(dst_sel),
        .sine_enable(sine_enable), .sine_amp(sine_amp),
        .sine_phase_step(sine_phase_step), .sine_den_min(sine_den_min),
        .epsilon(epsilon), .tanh_enable(tanh_enable),
        .load_en(load_en), .load_row(load_row), .load_col(load_col),
        .load_state(load_state), .read_row(read_row), .read_col(read_col),
        .read_state(read_state), .array_done(array_done),
        .array_busy(array_busy), .global_converged(global_converged),
        .step_count(step_count)
    );

    assign led[0]    = array_busy;
    assign led[1]    = global_converged;
    assign led[2]    = array_done;
    assign led[7:3]  = 5'd0;
    assign led[15:8] = step_count[7:0];

endmodule
`default_nettype wire
