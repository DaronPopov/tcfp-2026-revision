module system06(input clk,rst,rx_valid,tx_busy,input [7:0] rx_data,
output tx_start,output [7:0] tx_data,output issue,busy,done,output [2:0] op,
output [127:0] observed);
wire rx_error=0;
    wire        array_start, array_busy, array_done, global_converged;
    wire [15:0] step_count, max_global_steps;
    wire [2:0]  opcode;
    wire        micro_mode;
    wire [1:0]  src_a_sel, src_b_sel, dst_sel;
    wire [7:0]  type_tag, iterations;
    wire signed [31:0] weight_n, weight_s, weight_e, weight_w;
    wire signed [31:0] epsilon, sine_amp, sine_den_min;
    wire        sine_enable, load_en; wire [2:0] tanh_enable;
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

    // 7x7 toroidal array — 49 tiles, ~686/740 DSPs on xc7a200t
    tcfp_toroidal_array #(
        .ROWS(7),
        .COLS(7)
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

assign issue=array_start;
assign busy=array_busy;
assign done=array_done;
assign op=opcode;
assign observed=read_state;
endmodule
