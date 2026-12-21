// Q16.16 Sequential Divider — shift-and-subtract
// Computes: y = saturate((a << 16) / b) in Q16.16 format
// Latency: 50 cycles (vs 4 in the old pipelined version)
// LUT cost: ~200 (vs ~4000 for the combinational divider)
// Interface is identical to the old pipelined version.
`default_nettype none
module q16_16_divider_pipe #(
    parameter integer LATENCY = 4  // Ignored — kept for compatibility
) (
    input  wire              clk,
    input  wire              rst,
    input  wire              start,
    input  wire signed [31:0] a,
    input  wire signed [31:0] b,
    output reg  signed [31:0] y,
    output reg               busy,
    output reg               done
);
    localparam S_IDLE = 2'd0;
    localparam S_DIV  = 2'd1;
    localparam S_OUT  = 2'd2;

    reg [1:0]  state;
    reg        sign_result;
    reg [47:0] dividend;    // |a| << 16
    reg [31:0] divisor;     // |b|
    reg [47:0] quotient;    // Unsigned result, built 1 bit/cycle
    reg [31:0] remainder;
    reg [5:0]  count;       // 0..47

    // Absolute values (works for 0x80000000 due to 2's complement wrap)
    wire [31:0] a_abs = a[31] ? (-a) : a;
    wire [31:0] b_abs = b[31] ? (-b) : b;

    // Restoring division: shift remainder, compare, subtract
    wire [32:0] shifted_rem = {remainder, dividend[47]};
    wire        sub_ok      = (shifted_rem >= {1'b0, divisor});
    wire [31:0] new_rem     = sub_ok ? (shifted_rem[31:0] - divisor)
                                     : shifted_rem[31:0];

    always @(posedge clk or posedge rst) begin
        if (rst) begin
            state       <= S_IDLE;
            y           <= 32'sd0;
            busy        <= 1'b0;
            done        <= 1'b0;
            sign_result <= 1'b0;
            dividend    <= 48'd0;
            divisor     <= 32'd0;
            quotient    <= 48'd0;
            remainder   <= 32'd0;
            count       <= 6'd0;
        end else begin
            done <= 1'b0;

            case (state)
                S_IDLE: begin
                    if (start && !busy) begin
                        if (b == 32'sd0) begin
                            // Divide by zero: saturate based on sign of a
                            y    <= a[31] ? 32'sh8000_0000 : 32'sh7FFF_FFFF;
                            done <= 1'b1;
                        end else begin
                            sign_result <= a[31] ^ b[31];
                            dividend    <= {a_abs, 16'd0};
                            divisor     <= b_abs;
                            quotient    <= 48'd0;
                            remainder   <= 32'd0;
                            count       <= 6'd0;
                            busy        <= 1'b1;
                            state       <= S_DIV;
                        end
                    end
                end

                S_DIV: begin
                    // One bit of restoring division per cycle
                    quotient  <= {quotient[46:0], sub_ok};
                    remainder <= new_rem;
                    dividend  <= {dividend[46:0], 1'b0};
                    count     <= count + 6'd1;

                    if (count == 6'd47)
                        state <= S_OUT;
                end

                S_OUT: begin
                    // Apply sign and saturate to signed 32-bit Q16.16
                    if (|quotient[47:31]) begin
                        // Unsigned quotient > MAX positive Q16.16
                        y <= sign_result ? 32'sh8000_0000 : 32'sh7FFF_FFFF;
                    end else begin
                        y <= sign_result ? (-quotient[31:0]) : quotient[31:0];
                    end
                    busy  <= 1'b0;
                    done  <= 1'b1;
                    state <= S_IDLE;
                end
            endcase
        end
    end
endmodule
`default_nettype wire
