module state_stack_384_pack (
    input  wire [7:0]   type_tag,
    input  wire [7:0]   adapter_id,
    input  wire [7:0]   flags,
    input  wire [31:0]  sample_id,
    input  wire [31:0]  sequence_id,
    input  wire [127:0] operand_state,
    input  wire [127:0] final_state,
    output wire [383:0] state_stack
);
    wire [127:0] header;

    // Header layout:
    // [7:0]   type_tag
    // [15:8]  adapter_id
    // [23:16] flags
    // [31:24] reserved
    // [63:32] sample_id
    // [95:64] sequence_id
    // [127:96] reserved
    assign header[7:0] = type_tag;
    assign header[15:8] = adapter_id;
    assign header[23:16] = flags;
    assign header[31:24] = 8'd0;
    assign header[63:32] = sample_id;
    assign header[95:64] = sequence_id;
    assign header[127:96] = 32'd0;

    // Hierarchical stack:
    // [127:0]   header
    // [255:128] operand_state (post-encode, pre-core)
    // [383:256] final_state   (post-core)
    assign state_stack[127:0] = header;
    assign state_stack[255:128] = operand_state;
    assign state_stack[383:256] = final_state;
endmodule
