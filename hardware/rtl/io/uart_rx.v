// UART Receiver — 8N1, parameterizable baud rate
// Default: 921600 baud at 100 MHz (CLKS_PER_BIT = 109)
`default_nettype none
module uart_rx #(
    parameter CLKS_PER_BIT = 109
) (
    input  wire       clk,
    input  wire       rst,
    input  wire       rx_serial,
    output reg  [7:0] rx_data,
    output reg        rx_valid,
    output reg        rx_error
);
    localparam S_IDLE  = 2'd0;
    localparam S_START = 2'd1;
    localparam S_DATA  = 2'd2;
    localparam S_STOP  = 2'd3;

    localparam S_RECOVER = 3'd4;
    reg [2:0]  state;
    reg [15:0] clk_count;
    reg [2:0]  bit_index;
    reg [7:0]  rx_shift;

    // Double-flop synchronizer for metastability
    reg rx_sync_0, rx_sync_1;
    always @(posedge clk) begin
        rx_sync_0 <= rx_serial;
        rx_sync_1 <= rx_sync_0;
    end

    always @(posedge clk or posedge rst) begin
        if (rst) begin
            state     <= S_IDLE;
            clk_count <= 16'd0;
            bit_index <= 3'd0;
            rx_shift  <= 8'd0;
            rx_data   <= 8'd0;
            rx_valid  <= 1'b0;
            rx_error  <= 1'b0;
        end else begin
            rx_valid <= 1'b0;
            rx_error <= 1'b0;

            case (state)
                S_IDLE: begin
                    if (rx_sync_1 == 1'b0) begin
                        // Falling edge detected — possible start bit
                        clk_count <= 16'd0;
                        state     <= S_START;
                    end
                end

                S_START: begin
                    // Sample at middle of start bit
                    if (clk_count == (CLKS_PER_BIT - 1) / 2) begin
                        if (rx_sync_1 == 1'b0) begin
                            // Valid start bit
                            clk_count <= 16'd0;
                            bit_index <= 3'd0;
                            state     <= S_DATA;
                        end else begin
                            // False start — back to idle
                            state <= S_IDLE;
                        end
                    end else begin
                        clk_count <= clk_count + 16'd1;
                    end
                end

                S_DATA: begin
                    if (clk_count == CLKS_PER_BIT - 1) begin
                        clk_count <= 16'd0;
                        rx_shift[bit_index] <= rx_sync_1;
                        if (bit_index == 3'd7) begin
                            state <= S_STOP;
                        end else begin
                            bit_index <= bit_index + 3'd1;
                        end
                    end else begin
                        clk_count <= clk_count + 16'd1;
                    end
                end

                S_STOP: begin
                    // Wait for middle of stop bit
                    if (clk_count == CLKS_PER_BIT - 1) begin
                        if (rx_sync_1) begin
                            rx_valid <= 1'b1;
                            rx_data  <= rx_shift;
                            state    <= S_IDLE;
                        end else begin
                            rx_error <= 1'b1;
                            state <= S_RECOVER;
                        end
                    end else begin
                        clk_count <= clk_count + 16'd1;
                    end
                end
                S_RECOVER: if (rx_sync_1) state <= S_IDLE;
            endcase
        end
    end
endmodule
`default_nettype wire
