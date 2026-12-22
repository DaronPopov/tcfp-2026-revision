`default_nettype none
module h01 #(parameter SIDE=2)(
 input wire refclk, btnC, uart_rxd, output wire uart_txd, led);
 wire clk, locked;
`ifdef H01_SIM
 assign clk=refclk;
 assign locked=1;
`else
 wire fb, rawclk;
 PLLE2_BASE #(.CLKIN1_PERIOD(10.0),.DIVCLK_DIVIDE(1),.CLKFBOUT_MULT(10),.CLKOUT0_DIVIDE(20))
 pll(.CLKIN1(refclk),.PWRDWN(1'b0),.RST(1'b0),.CLKFBIN(fb),.CLKFBOUT(fb),.CLKOUT0(rawclk),.LOCKED(locked));
 BUFG g(.I(rawclk),.O(clk));
`endif
 localparam CLKS_PER_BIT=434;
 (* ASYNC_REG="TRUE" *) reg [1:0] button=3, good=0;
 reg [18:0] settle=0;
 always @(posedge clk) begin
   button <= {button[0],btnC};
   good <= {good[0],locked};
   if(button[1] || !good[1]) settle<=0;
   else if(!settle[18]) settle<=settle+1'b1;
 end
 // Keep the session initializer active for 128 clock edges after lock.
 // A button reset must not reinitialize the generation.
 reg [7:0] lock_age=0;
 always @(posedge clk)
   if(!good[1]) lock_age<=0;
   else if(!lock_age[7]) lock_age<=lock_age+1'b1;
 wire rst=!settle[18];
 reg [24:0] beat=0;
 always @(posedge clk) if(rst) beat<=0; else beat<=beat+1'b1;
 assign led=beat[24];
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

    wire [3:0] taps; wire fire;
    tcfp_cmd_interface u_cmd (.boot(!lock_age[7]),.taps(taps),.fire(fire),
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

    // ---- Reduced Toroidal Array ----
    tcfp_toroidal_array #(
        .ROWS(SIDE),
        .COLS(SIDE)
    ) u_array (.taps(taps),.fire(fire),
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

endmodule
`default_nettype wire
