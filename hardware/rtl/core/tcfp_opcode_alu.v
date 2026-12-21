module tcfp_opcode_alu (
    input  wire [2:0]        opcode,
    input  wire signed [31:0] op_a,
    input  wire signed [31:0] op_b,
    output wire signed [31:0] result
);
    // Opcode map:
    // 3'b000 -> ADD
    // 3'b001 -> SUB
    // 3'b010 -> MUL
    // 3'b011 -> PASS op_a
    // 3'b100 -> handled by pipelined divider path outside this module
    wire signed [31:0] add_res;
    wire signed [31:0] sub_res;
    wire signed [31:0] mul_res;

    q16_16_adder u_add (
        .a(op_a),
        .b(op_b),
        .y(add_res)
    );

    q16_16_adder #(.SUB(1)) u_sub (
        .a(op_a),
        .b(op_b),
        .y(sub_res)
    );

    q16_16_multiplier u_mul (
        .a(op_a),
        .b(op_b),
        .y(mul_res)
    );

    assign result = (opcode == 3'b000) ? add_res :
                    (opcode == 3'b001) ? sub_res :
                    (opcode == 3'b010) ? mul_res :
                    op_a;
endmodule
