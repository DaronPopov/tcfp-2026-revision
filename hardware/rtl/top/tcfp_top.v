module tcfp_top (
    input  wire         clk,
    input  wire         rst,
    input  wire         start,
    input  wire [127:0] state_in,
    input  wire signed [31:0] epsilon,
    output wire [127:0] state_out,
    output wire         convergence_flag,
    output wire         done
);
    toroidal_loop u_toroidal_loop (
        .clk(clk),
        .rst(rst),
        .start(start),
        .state_in(state_in),
        .epsilon(epsilon),
        .state_out(state_out),
        .convergence_flag(convergence_flag),
        .done(done)
    );
endmodule
