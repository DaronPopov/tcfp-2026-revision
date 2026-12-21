module tlsf_state_slot_allocator #(
    parameter integer TOTAL_SLOTS = 16
) (
    input  wire clk,
    input  wire rst,

    input  wire alloc_req,
    input  wire [$clog2(TOTAL_SLOTS)-1:0] alloc_size_log2,
    output reg  alloc_grant,
    output reg  alloc_fail,
    output reg  [$clog2(TOTAL_SLOTS)-1:0] alloc_index,

    input  wire free_req,
    input  wire [$clog2(TOTAL_SLOTS)-1:0] free_index,
    input  wire [$clog2(TOTAL_SLOTS)-1:0] free_size_log2,
    output reg  free_error,

    output reg  [$clog2(TOTAL_SLOTS):0] free_slots,
    output reg  [$clog2(TOTAL_SLOTS):0] fl_bitmap
);
    localparam integer SLOT_BITS = $clog2(TOTAL_SLOTS);
    localparam integer MAX_CLASS = SLOT_BITS;

    // free_map[class][block_idx]
    // class c represents blocks of size 2^c slots.
    reg [TOTAL_SLOTS-1:0] free_map [0:MAX_CLASS];

    reg alloc_found_comb;
    reg [SLOT_BITS-1:0] alloc_class_comb;
    reg [SLOT_BITS-1:0] alloc_block_comb;

    integer c, fc, fb, rc;
    integer b;
    integer block_count_alloc;
    reg has_free_alloc;
    reg [SLOT_BITS-1:0] first_idx_alloc;
    integer block_count_fl;
    reg has_free_fl;
    integer block_count_seq;

    reg [SLOT_BITS-1:0] split_class;
    reg [SLOT_BITS-1:0] split_block;
    reg [SLOT_BITS-1:0] merge_class;
    reg [SLOT_BITS-1:0] merge_block;
    reg [SLOT_BITS-1:0] buddy_block;
    reg merge_active;
    integer step_i;
    // Only a granted base with its exact class can release a region.
    reg [TOTAL_SLOTS-1:0] live;
    reg [SLOT_BITS-1:0] live_class [0:TOTAL_SLOTS-1];
    reg valid_free_req;

    reg [SLOT_BITS:0] free_slots_next;

    function [SLOT_BITS:0] slots_from_size;
        input [SLOT_BITS-1:0] sz;
        begin
            slots_from_size = ({{SLOT_BITS{1'b0}}, 1'b1} << sz);
        end
    endfunction

    always @* begin
        block_count_alloc = 0;
        has_free_alloc = 0;
        first_idx_alloc = 0;
        alloc_found_comb = 1'b0;
        alloc_class_comb = {SLOT_BITS{1'b0}};
        alloc_block_comb = {SLOT_BITS{1'b0}};

        if (alloc_size_log2 <= MAX_CLASS[SLOT_BITS-1:0]) begin
            for (c = 0; c <= MAX_CLASS; c = c + 1) begin
                if ((c >= alloc_size_log2) && !alloc_found_comb) begin
                    block_count_alloc = (TOTAL_SLOTS >> c);
                    has_free_alloc = 1'b0;
                    first_idx_alloc = {SLOT_BITS{1'b0}};
                    for (b = 0; b < TOTAL_SLOTS; b = b + 1) begin
                        if ((b < block_count_alloc) && free_map[c][b] && !has_free_alloc) begin
                            has_free_alloc = 1'b1;
                            first_idx_alloc = b[SLOT_BITS-1:0];
                        end
                    end
                    if (has_free_alloc) begin
                        alloc_found_comb = 1'b1;
                        alloc_class_comb = c[SLOT_BITS-1:0];
                        alloc_block_comb = first_idx_alloc;
                    end
                end
            end
        end
    end

    always @* begin
        fl_bitmap = {(MAX_CLASS + 1){1'b0}};
        for (fc = 0; fc <= MAX_CLASS; fc = fc + 1) begin
            block_count_fl = (TOTAL_SLOTS >> fc);
            has_free_fl = 1'b0;
            for (fb = 0; fb < TOTAL_SLOTS; fb = fb + 1) begin
                if ((fb < block_count_fl) && free_map[fc][fb]) begin
                    has_free_fl = 1'b1;
                end
            end
            fl_bitmap[fc] = has_free_fl;
        end
    end

    always @(posedge clk or posedge rst) begin
        if (rst) begin
            live <= 0;
            for (rc = 0; rc <= MAX_CLASS; rc = rc + 1) begin
                free_map[rc] <= {TOTAL_SLOTS{1'b0}};
            end
            free_map[MAX_CLASS][0] <= 1'b1;

            alloc_grant <= 1'b0;
            alloc_fail <= 1'b0;
            alloc_index <= {SLOT_BITS{1'b0}};
            free_error <= 1'b0;
            free_slots <= TOTAL_SLOTS[SLOT_BITS:0];
        end else begin
            alloc_grant <= 1'b0;
            alloc_fail <= 1'b0;
            free_error <= 1'b0;
            free_slots_next = free_slots;

            if (alloc_req) begin
                if (free_req || alloc_size_log2 > MAX_CLASS[SLOT_BITS-1:0]) begin
                    alloc_fail <= 1'b1;
                end else if (alloc_found_comb) begin
                    split_class = alloc_class_comb;
                    split_block = alloc_block_comb;

                    free_map[split_class][split_block] <= 1'b0;

                    for (step_i = 0; step_i < MAX_CLASS; step_i = step_i + 1) begin
                        if (split_class > alloc_size_log2) begin
                            split_class = split_class - 1'b1;
                            split_block = (split_block << 1);
                            free_map[split_class][split_block + 1'b1] <= 1'b1;
                        end
                    end

                    alloc_grant <= 1'b1;
                    alloc_index <= (split_block << alloc_size_log2);
                    live[split_block << alloc_size_log2] <= 1'b1;
                    live_class[split_block << alloc_size_log2] <= alloc_size_log2;
                    if (free_slots_next >= slots_from_size(alloc_size_log2)) begin
                        free_slots_next = free_slots_next - slots_from_size(alloc_size_log2);
                    end else begin
                        free_slots_next = {SLOT_BITS + 1{1'b0}};
                    end
                end else begin
                    alloc_fail <= 1'b1;
                end
            end

            if (free_req) begin
                valid_free_req = live[free_index] &&
                                 (live_class[free_index] == free_size_log2);
                if (!valid_free_req) begin
                    free_error <= 1'b1;
                end else begin
                    live[free_index] <= 1'b0;
                    merge_class = free_size_log2;
                    merge_block = (free_index >> free_size_log2);
                    merge_active = 1'b1;

                    for (step_i = 0; step_i < MAX_CLASS; step_i = step_i + 1) begin
                        if (merge_active && (merge_class < MAX_CLASS[SLOT_BITS-1:0])) begin
                            buddy_block = (merge_block ^ {{(SLOT_BITS-1){1'b0}}, 1'b1});
                            block_count_seq = (TOTAL_SLOTS >> merge_class);

                            if ((buddy_block < block_count_seq) && free_map[merge_class][buddy_block]) begin
                                free_map[merge_class][buddy_block] <= 1'b0;
                                merge_block = (merge_block >> 1);
                                merge_class = merge_class + 1'b1;
                            end else begin
                                merge_active = 1'b0;
                            end
                        end
                    end

                    free_map[merge_class][merge_block] <= 1'b1;
                    free_slots_next = free_slots_next + slots_from_size(free_size_log2);
                end
            end

            free_slots <= free_slots_next;
        end
    end
endmodule
