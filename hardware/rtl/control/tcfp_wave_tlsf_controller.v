module tcfp_wave_tlsf_controller #(
    parameter integer TOTAL_SLOTS = 16
) (
    input  wire clk,
    input  wire rst,

    input  wire launch_valid,
    input  wire [$clog2(TOTAL_SLOTS)-1:0] launch_size_log2,
    input  wire [2:0] launch_program_steps,
    output wire launch_ready,

    output reg  dispatch_valid,
    output reg  [7:0] dispatch_wave_id,
    output reg  [$clog2(TOTAL_SLOTS)-1:0] dispatch_slot_index,
    output reg  [$clog2(TOTAL_SLOTS)-1:0] dispatch_size_log2,
    output reg  [2:0] dispatch_program_steps,
    output reg  alloc_reject,

    input  wire complete_valid,
    input  wire [$clog2(TOTAL_SLOTS)-1:0] complete_slot_index,
    input  wire [$clog2(TOTAL_SLOTS)-1:0] complete_size_log2,
    output wire complete_error,

    output wire [$clog2(TOTAL_SLOTS):0] debug_free_slots,
    output wire [$clog2(TOTAL_SLOTS):0] debug_fl_bitmap
);
    localparam integer SLOT_BITS = $clog2(TOTAL_SLOTS);

    reg pending_valid;
    reg [SLOT_BITS-1:0] pending_size_log2;
    reg [2:0] pending_program_steps;
    reg [7:0] next_wave_id;

    reg alloc_req;
    reg [SLOT_BITS-1:0] alloc_size_log2;
    wire alloc_grant;
    wire alloc_fail;
    wire [SLOT_BITS-1:0] alloc_index;

    assign launch_ready = !pending_valid;
    assign complete_error = free_error_i;

    wire free_error_i;

    tlsf_state_slot_allocator #(
        .TOTAL_SLOTS(TOTAL_SLOTS)
    ) u_allocator (
        .clk(clk),
        .rst(rst),
        .alloc_req(alloc_req),
        .alloc_size_log2(alloc_size_log2),
        .alloc_grant(alloc_grant),
        .alloc_fail(alloc_fail),
        .alloc_index(alloc_index),
        .free_req(complete_valid),
        .free_index(complete_slot_index),
        .free_size_log2(complete_size_log2),
        .free_error(free_error_i),
        .free_slots(debug_free_slots),
        .fl_bitmap(debug_fl_bitmap)
    );

    always @(posedge clk or posedge rst) begin
        if (rst) begin
            pending_valid <= 1'b0;
            pending_size_log2 <= {SLOT_BITS{1'b0}};
            pending_program_steps <= 3'd0;
            next_wave_id <= 8'd0;

            alloc_req <= 1'b0;
            alloc_size_log2 <= {SLOT_BITS{1'b0}};

            dispatch_valid <= 1'b0;
            dispatch_wave_id <= 8'd0;
            dispatch_slot_index <= {SLOT_BITS{1'b0}};
            dispatch_size_log2 <= {SLOT_BITS{1'b0}};
            dispatch_program_steps <= 3'd0;
            alloc_reject <= 1'b0;
        end else begin
            dispatch_valid <= 1'b0;
            alloc_reject <= 1'b0;
            alloc_req <= 1'b0;

            if (!pending_valid && launch_valid) begin
                pending_valid <= 1'b1;
                pending_size_log2 <= launch_size_log2;
                pending_program_steps <= launch_program_steps;
                alloc_req <= 1'b1;
                alloc_size_log2 <= launch_size_log2;
            end

            if (pending_valid) begin
                if (alloc_grant) begin
                    dispatch_valid <= 1'b1;
                    dispatch_wave_id <= next_wave_id;
                    dispatch_slot_index <= alloc_index;
                    dispatch_size_log2 <= pending_size_log2;
                    dispatch_program_steps <= pending_program_steps;
                    next_wave_id <= next_wave_id + 8'd1;
                    pending_valid <= 1'b0;
                end else if (alloc_fail) begin
                    alloc_reject <= 1'b1;
                    pending_valid <= 1'b0;
                end
            end
        end
    end
endmodule
