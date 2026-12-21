module toroidal_loop (
    input  wire         clk,
    input  wire         rst,
    input  wire         start,
    input  wire [127:0] state_in,
    input  wire signed [31:0] epsilon,
    output reg  [127:0] state_out,
    output reg          convergence_flag,
    output reg          done
);
    // Packed 128-bit TL state layout:
    // [31:0]   phase_state   (Q16.16)
    // [63:32]  field_state   (Q16.16)
    // [95:64]  coupling_acc  (Q16.16)
    // [127:96] bias          (Q16.16)
    wire signed [31:0] phase_state;
    wire signed [31:0] field_state;
    wire signed [31:0] coupling_accum;
    wire signed [31:0] bias;

    assign phase_state   = state_in[31:0];
    assign field_state   = state_in[63:32];
    assign coupling_accum = state_in[95:64];
    assign bias          = state_in[127:96];

    // f(field) and g(phase) are modeled as identity mappings for this first core slice.
    wire signed [31:0] add_0;
    wire signed [31:0] add_1;
    wire signed [31:0] phase_next;
    wire signed [31:0] field_next;
    wire signed [32:0] phase_delta;
    wire signed [32:0] phase_delta_abs;

    q16_16_adder u_add_0 (
        .a(phase_state),
        .b(field_state),
        .y(add_0)
    );

    q16_16_adder u_add_1 (
        .a(add_0),
        .b(coupling_accum),
        .y(add_1)
    );

    q16_16_adder u_add_2 (
        .a(add_1),
        .b(bias),
        .y(phase_next)
    );

    assign field_next = phase_state;
    assign phase_delta = {phase_next[31],phase_next} - {phase_state[31],phase_state};
    assign phase_delta_abs = phase_delta[32] ? -phase_delta : phase_delta;

    always @(posedge clk or posedge rst) begin
        if (rst) begin
            state_out <= 128'd0;
            convergence_flag <= 1'b0;
            done <= 1'b0;
        end else if (start) begin
            state_out[31:0] <= phase_next;
            state_out[63:32] <= field_next;
            state_out[95:64] <= coupling_accum;
            state_out[127:96] <= bias;
            convergence_flag <= (phase_delta_abs < epsilon);
            done <= 1'b1;
        end else begin
            done <= 1'b0;
        end
    end
endmodule
