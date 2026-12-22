// TCFP Command Interface
// UART-based register file and lightweight program runner for host control.
//
// Protocol (over UART, 8N1):
//   Legacy write:
//     0x57 'W' | addr[7:0] | data[31:24] | data[23:16] | data[15:8] | data[7:0]
//     -> 0x06 (ACK)
//
//   Legacy read:
//     0x52 'R' | addr[7:0]
//     -> data[31:24] | data[23:16] | data[15:8] | data[7:0]
//
//   Burst write (single ACK):
//     0x42 'B' | count[7:0] | (addr[7:0] | data[31:24] | data[23:16] | data[15:8] | data[7:0]) * count
//     -> 0x06 (ACK) or 0x15 (NAK)
//
//   Program upload (single ACK):
//     0x50 'P' | count[15:8] | count[7:0] | ctrl_word[31:24] ... ctrl_word[7:0] * count
//     -> 0x06 (ACK) or 0x15 (NAK)
//
//   Fused execute (single terminal response word):
//     0x58 'X' | type_tag[7:0] | max_steps[15:8] | max_steps[7:0] |
//       count[15:8] | count[7:0] | ctrl_word[31:24] ... ctrl_word[7:0] * count
//     -> resp[31:16]=step_count, resp[3]=error, resp[2]=done, resp[1]=converged, resp[0]=busy
//
//   Execute batch descriptors (single terminal response word):
//     0x59 'Y' | desc_count[7:0] |
//       (type_tag[7:0] | max_steps[15:8] | max_steps[7:0] |
//        prog_start[15:8] | prog_start[7:0] |
//        prog_len[15:8] | prog_len[7:0] |
//        repeat_count[15:8] | repeat_count[7:0]) * desc_count
//     -> resp[31:16]=step_count, resp[3]=error, resp[2]=done, resp[1]=converged, resp[0]=busy
//
//   Tile load batch (single ACK):
//     0x4C 'L' | count[7:0] |
//       (addr[7:0] | phase[31:24]..phase[7:0] | field[31:24]..field[7:0] |
//        coupling[31:24]..coupling[7:0] | bias[31:24]..bias[7:0]) * count
//     -> 0x06 (ACK) or 0x15 (NAK)
//
//   Tile read batch (ACK + packed payload):
//     0x51 'Q' | count[7:0] | addr[7:0] * count
//     -> 0x06 (ACK), then (phase|field|coupling|bias) * count
//        each lane packed as 32-bit big-endian word
//
//   Tile fused execute stream (status + packed payload):
//     0x5A 'Z' | count[7:0] |
//       type_tag[7:0] | max_steps[15:8] | max_steps[7:0] |
//       prog_start[15:8] | prog_start[7:0] |
//       prog_len[15:8] | prog_len[7:0] |
//       repeat_count[15:8] | repeat_count[7:0] |
//       (addr[7:0] | phase[31:24]..phase[7:0] | field[31:24]..field[7:0] |
//        coupling[31:24]..coupling[7:0] | bias[31:24]..bias[7:0]) * count
//     -> resp[31:16]=step_count, resp[3]=error, resp[2]=done, resp[1]=converged, resp[0]=busy
//        then (phase|field|coupling|bias) * count
//
// Register map additions:
//   0x19 PROG_CTRL   RW [0]=prog_start, [1]=clear_status, [2]=abort
//                    R  [0]=prog_busy, [1]=prog_done_sticky, [2]=prog_error
//   0x1A PROG_LEN    RW [15:0] program length
//   0x1B PROG_INDEX  R  [15:0] current step index
//   0x1C PROG_CAPS   R  [15:0]=PROG_DEPTH, [16]=burst_write, [17]=program_upload,
//                       [18]=program_runner, [19]=fused_execute, [20]=exec_batch,
//                       [21]=tile_load_batch, [22]=tile_read_batch, [23]=tile_fused_exec
`default_nettype none
module tcfp_cmd_interface #(
    parameter integer PROG_DEPTH = 512,
    parameter integer BATCH_DEPTH = 16
) (
    input  wire        clk,
    input  wire        rst,

    // UART byte-level interface
    input  wire [7:0]  rx_data,
    input  wire        rx_valid,
    input  wire        rx_error,
    output reg  [7:0]  tx_data,
    input wire [3:0] taps, input wire fire, input wire boot,
    output reg         tx_start,
    input  wire        tx_busy,

    // To/from toroidal array
    output reg         array_start,
    input  wire        array_busy,
    input  wire        array_done,
    input  wire        global_converged,
    input  wire [15:0] step_count,

    output reg  [15:0] max_global_steps,
    output reg  [2:0]  opcode,
    output reg         micro_mode,
    output reg  [1:0]  src_a_sel,
    output reg  [1:0]  src_b_sel,
    output reg  [1:0]  dst_sel,
    output reg  [7:0]  type_tag,
    output reg  [7:0]  iterations,
    output reg  signed [31:0] weight_n,
    output reg  signed [31:0] weight_s,
    output reg  signed [31:0] weight_e,
    output reg  signed [31:0] weight_w,
    output reg  signed [31:0] epsilon,
    output reg  signed [31:0] sine_amp,
    output reg         sine_enable,
    output reg  [7:0]  sine_phase_step,
    output reg  signed [31:0] sine_den_min,
    output reg [2:0]   tanh_enable,

    // State load interface
    output reg         load_en,
    output reg  [3:0]  load_row,
    output reg  [3:0]  load_col,
    output reg  [127:0] load_state,

    // State read interface
    output reg  [3:0]  read_row,
    output reg  [3:0]  read_col,
    input  wire [127:0] read_state
);
    // Command bytes
    localparam [7:0] CMD_WRITE       = 8'h57;
    localparam [7:0] CMD_READ        = 8'h52;
    localparam [7:0] CMD_BURST_WRITE = 8'h42;
    localparam [7:0] CMD_PROG_UPLOAD = 8'h50;
    localparam [7:0] CMD_EXEC_PROGRAM   = 8'h58;
    localparam [7:0] CMD_EXEC_BATCH     = 8'h59;
    localparam [7:0] CMD_TILE_LOAD_BATCH = 8'h4C;
    localparam [7:0] CMD_TILE_READ_BATCH = 8'h51;
    localparam [7:0] CMD_TILE_FUSED_EXEC = 8'h5A;
    localparam [7:0] RESP_ACK           = 8'h06;
    localparam [7:0] RESP_NAK           = 8'h15;

    // Register map
    localparam [4:0] REG_CONTROL       = 5'h00;
    localparam [4:0] REG_STATUS        = 5'h01;
    localparam [4:0] REG_STEP_COUNT    = 5'h02;
    localparam [4:0] REG_MAX_STEPS     = 5'h03;
    localparam [4:0] REG_OPCODE_CFG    = 5'h04;
    localparam [4:0] REG_TYPE_TAG      = 5'h05;
    localparam [4:0] REG_ITERATIONS    = 5'h06;
    localparam [4:0] REG_WEIGHT_N      = 5'h07;
    localparam [4:0] REG_WEIGHT_S      = 5'h08;
    localparam [4:0] REG_WEIGHT_E      = 5'h09;
    localparam [4:0] REG_WEIGHT_W      = 5'h0A;
    localparam [4:0] REG_EPSILON       = 5'h0B;
    localparam [4:0] REG_SINE_AMP      = 5'h0C;
    localparam [4:0] REG_SINE_CFG      = 5'h0D;
    localparam [4:0] REG_SINE_DEN_MIN  = 5'h0E;
    localparam [4:0] REG_LOAD_ADDR     = 5'h0F;
    localparam [4:0] REG_LOAD_PHASE    = 5'h10;
    localparam [4:0] REG_LOAD_FIELD    = 5'h11;
    localparam [4:0] REG_LOAD_COUPLING = 5'h12;
    localparam [4:0] REG_LOAD_BIAS     = 5'h13;
    localparam [4:0] REG_READ_ADDR     = 5'h14;
    localparam [4:0] REG_READ_PHASE    = 5'h15;
    localparam [4:0] REG_READ_FIELD    = 5'h16;
    localparam [4:0] REG_READ_COUPLING = 5'h17;
    localparam [4:0] REG_READ_BIAS     = 5'h18;
    localparam [4:0] REG_PROG_CTRL     = 5'h19;
    localparam [4:0] REG_PROG_LEN      = 5'h1A;
    localparam [4:0] REG_PROG_INDEX    = 5'h1B;
    localparam [4:0] REG_PROG_CAPS     = 5'h1C;

    localparam [15:0] PROG_DEPTH_U16   = PROG_DEPTH;
    localparam [7:0]  BATCH_DEPTH_U8   = BATCH_DEPTH;

    // Capability bits (PROG_CAPS[23:16])
    localparam        CAP_BURST_WRITE      = 1'b1;
    localparam        CAP_PROG_UPLOAD      = 1'b1;
    localparam        CAP_PROG_RUNNER      = 1'b1;
    localparam        CAP_FUSED_EXEC       = 1'b1;
    localparam        CAP_EXEC_BATCH       = 1'b1;
    localparam        CAP_TILE_LOAD_BATCH  = 1'b1;
    localparam        CAP_TILE_READ_BATCH  = 1'b1;
    localparam        CAP_TILE_FUSED_EXEC  = 1'b1;

    // Protocol FSM states
    localparam [5:0] P_IDLE      = 6'd0;
    localparam [5:0] P_ADDR      = 6'd1;
    localparam [5:0] P_WDATA3    = 6'd2;
    localparam [5:0] P_WDATA2    = 6'd3;
    localparam [5:0] P_WDATA1    = 6'd4;
    localparam [5:0] P_WDATA0    = 6'd5;
    localparam [5:0] P_RESPOND   = 6'd6;
    localparam [5:0] P_BCOUNT    = 6'd7;
    localparam [5:0] P_BADDR     = 6'd8;
    localparam [5:0] P_BDATA3    = 6'd9;
    localparam [5:0] P_BDATA2    = 6'd10;
    localparam [5:0] P_BDATA1    = 6'd11;
    localparam [5:0] P_BDATA0    = 6'd12;
    localparam [5:0] P_PCOUNT_H  = 6'd13;
    localparam [5:0] P_PCOUNT_L  = 6'd14;
    localparam [5:0] P_PDATA3    = 6'd15;
    localparam [5:0] P_PDATA2    = 6'd16;
    localparam [5:0] P_PDATA1    = 6'd17;
    localparam [5:0] P_PDATA0    = 6'd18;
    localparam [5:0] P_X_TYPE    = 6'd19;
    localparam [5:0] P_X_MAX_H   = 6'd20;
    localparam [5:0] P_X_MAX_L   = 6'd21;
    localparam [5:0] P_X_COUNT_H = 6'd22;
    localparam [5:0] P_X_COUNT_L = 6'd23;
    localparam [5:0] P_X_DATA3   = 6'd24;
    localparam [5:0] P_X_DATA2   = 6'd25;
    localparam [5:0] P_X_DATA1   = 6'd26;
    localparam [5:0] P_X_DATA0   = 6'd27;
    localparam [5:0] P_X_WAIT    = 6'd28;
    localparam [5:0] P_Y_DCOUNT  = 6'd29;
    localparam [5:0] P_Y_DATA    = 6'd30;
    localparam [5:0] P_Y_WAIT    = 6'd31;
    localparam [5:0] P_L_COUNT   = 6'd32;
    localparam [5:0] P_L_DATA    = 6'd33;
    localparam [5:0] P_Q_COUNT   = 6'd34;
    localparam [5:0] P_Q_ADDR    = 6'd35;
    localparam [5:0] P_Q_ACK     = 6'd36;
    localparam [5:0] P_Q_PREP    = 6'd37;
    localparam [5:0] P_Q_SEND    = 6'd38;
    localparam [5:0] P_Z_COUNT   = 6'd39;
    localparam [5:0] P_Z_TYPE    = 6'd40;
    localparam [5:0] P_Z_MAX_H   = 6'd41;
    localparam [5:0] P_Z_MAX_L   = 6'd42;
    localparam [5:0] P_Z_START_H = 6'd43;
    localparam [5:0] P_Z_START_L = 6'd44;
    localparam [5:0] P_Z_LEN_H   = 6'd45;
    localparam [5:0] P_Z_LEN_L   = 6'd46;
    localparam [5:0] P_Z_REP_H   = 6'd47;
    localparam [5:0] P_Z_REP_L   = 6'd48;
    localparam [5:0] P_Z_DATA    = 6'd49;
    localparam [5:0] P_Z_WAIT    = 6'd50;
    localparam [5:0] P_Z_PREP    = 6'd51;
    localparam [5:0] P_Z_SEND    = 6'd52;

    // Program runner states
    localparam [2:0] PR_IDLE     = 3'd0;
    localparam [2:0] PR_LAUNCH   = 3'd1;
    localparam [2:0] PR_FETCH    = 3'd2;
    localparam [2:0] PR_DECODE   = 3'd3;
    localparam [2:0] PR_WAIT     = 3'd4;

    (* fsm_encoding = "sequential" *) reg [5:0]  proto_state;
    reg        is_write;
    reg [7:0]  cmd_addr;
    reg [31:0] cmd_wdata;

    // Burst write parser
    reg [7:0]  burst_count;
    reg [7:0]  burst_index;

    // Program upload parser
    reg [15:0] prog_rx_count;
    reg [15:0] prog_rx_index;
    reg [31:0] prog_rx_word;

    // Fused execute parser
    reg [7:0]  exec_type_tag;
    reg [15:0] exec_max_steps;
    reg [15:0] exec_count;
    reg [15:0] exec_index;
    reg [31:0] exec_word;

    // Execute batch parser + descriptor queue
    reg [7:0]  batch_desc_count;
    reg [7:0]  batch_parse_index;
    reg [7:0]  batch_exec_index;
    reg [3:0]  batch_field_byte;
    reg        batch_parse_error;
    reg [7:0]  batch_tmp_type_tag;
    reg [15:0] batch_tmp_max_steps;
    reg [15:0] batch_tmp_start;
    reg [15:0] batch_tmp_len;
    reg [15:0] batch_tmp_repeat;
    reg [7:0]  batch_type_mem   [0:BATCH_DEPTH-1];
    reg [15:0] batch_max_mem    [0:BATCH_DEPTH-1];
    reg [15:0] batch_start_mem  [0:BATCH_DEPTH-1];
    reg [15:0] batch_len_mem    [0:BATCH_DEPTH-1];
    reg [15:0] batch_repeat_mem [0:BATCH_DEPTH-1];

    // Tile load batch parser
    reg [7:0]  tile_load_count;
    reg [7:0]  tile_load_index;
    reg [4:0]  tile_load_field_byte;
    reg [7:0]  tile_load_addr;
    reg [31:0] tile_load_phase;
    reg [31:0] tile_load_field;
    reg [31:0] tile_load_coupling;
    reg [31:0] tile_load_bias;
    reg [7:0]  tile_exec_type_tag;
    reg [15:0] tile_exec_max_steps;
    reg [15:0] tile_exec_prog_start;
    reg [15:0] tile_exec_prog_len;
    reg [15:0] tile_exec_repeat;

    // Tile read batch parser/response
    reg [7:0]  tile_read_count;
    reg [7:0]  tile_read_parse_index;
    reg [7:0]  tile_read_resp_index;
    reg [1:0]  tile_read_lane;
    reg [7:0]  tile_read_addr_mem [0:255];

    // Response shift-out
    reg [31:0] resp_data;
    reg [1:0]  resp_byte_idx;
    reg        resp_pending;

    // Internal load staging registers
    reg [31:0] load_phase_reg;
    reg [31:0] load_field_reg;
    reg [31:0] load_coupling_reg;
    reg [31:0] load_bias_reg;
    reg [3:0]  load_row_reg;
    reg [3:0]  load_col_reg;

    // Program storage + runner state
    (* ram_style = "block" *) reg [31:0] prog_mem [0:PROG_DEPTH-1];
    reg        prog_mem_we;
    reg [15:0] prog_mem_waddr;
    reg [31:0] prog_mem_wdata;
    reg [15:0] prog_mem_raddr;
    reg [31:0] prog_mem_rdata;
    reg [15:0] prog_loaded_len;
    reg [15:0] prog_len;
    reg [15:0] prog_start_idx;
    reg [15:0] prog_end_idx;
    reg [15:0] prog_repeat_left;
    reg [15:0] prog_idx;
    reg [31:0] prog_curr_word;
    reg [2:0]  prog_state;
    reg        prog_busy;
    reg        prog_done_sticky;
    reg        prog_error;

    // Latch done status so host can poll it
    reg array_done_sticky;
    reg [4:0] mi;
    wire [31:0] mw;
    wire usable; wire [31:0] status_d,generation_d;
    h02_timer timer(clk,rst,prog_busy,array_start,array_busy,fire,taps,array_done,mi,mw,usable,status_d,generation_d,boot);

    // Full 32-bit write data: upper bytes from cmd_wdata, LSB from rx_data
    wire [31:0] full_wdata = {cmd_wdata[31:8], rx_data};
    wire [31:0] full_prog_word = {prog_rx_word[31:8], rx_data};
    wire [31:0] full_exec_word = {exec_word[31:8], rx_data};
    wire [15:0] full_batch_repeat = {batch_tmp_repeat[15:8], rx_data};
    wire [16:0] batch_tmp_end_idx = {1'b0, batch_tmp_start} + {1'b0, batch_tmp_len};
    wire [31:0] full_tile_load_phase    = {tile_load_phase[31:8], rx_data};
    wire [31:0] full_tile_load_field    = {tile_load_field[31:8], rx_data};
    wire [31:0] full_tile_load_coupling = {tile_load_coupling[31:8], rx_data};
    wire [31:0] full_tile_load_bias     = {tile_load_bias[31:8], rx_data};
    wire [15:0] full_tile_exec_repeat   = {tile_exec_repeat[15:8], rx_data};
    wire [16:0] tile_exec_end_idx_w     = {1'b0, tile_exec_prog_start} + {1'b0, tile_exec_prog_len};

    task queue_single_byte_response;
        input [7:0] value;
        begin
            resp_data     <= {24'd0, value};
            resp_byte_idx <= 2'd3;
            resp_pending  <= 1'b1;
        end
    endtask

    task queue_word_response;
        input [31:0] value;
        begin
            resp_data     <= value;
            resp_byte_idx <= 2'd0;
            resp_pending  <= 1'b1;
        end
    endtask

    task apply_register_write;
        input [7:0]  wr_addr;
        input [31:0] wr_data;
        begin
            // Do not alter shared controls during a run. Read selection
            // and runner abort/status remain available.
            if ((array_busy || prog_busy) && wr_addr[4:0] != REG_READ_ADDR &&
                wr_addr[4:0] != REG_PROG_CTRL) begin
                prog_error <= 1'b1;
            end else case (wr_addr[4:0])
                REG_CONTROL: begin
                    if (wr_data[0]) begin
                        if (!prog_busy) begin
                            array_start      <= 1'b1;
                            array_done_sticky <= 1'b0;
                        end else begin
                            prog_error <= 1'b1;
                        end
                    end
                    if (wr_data[1]) begin
                        load_en    <= 1'b1;
                        load_row   <= load_row_reg;
                        load_col   <= load_col_reg;
                        load_state <= {load_bias_reg, load_coupling_reg, load_field_reg, load_phase_reg};
                    end
                end
                REG_MAX_STEPS: max_global_steps <= wr_data[15:0];
                REG_OPCODE_CFG: begin
                    opcode     <= wr_data[2:0];
                    micro_mode <= wr_data[3];
                    src_a_sel  <= wr_data[5:4];
                    src_b_sel  <= wr_data[7:6];
                    dst_sel    <= wr_data[9:8];
                end
                REG_TYPE_TAG:      type_tag        <= wr_data[7:0];
                REG_ITERATIONS:    iterations      <= wr_data[7:0];
                REG_WEIGHT_N:      weight_n        <= wr_data;
                REG_WEIGHT_S:      weight_s        <= wr_data;
                REG_WEIGHT_E:      weight_e        <= wr_data;
                REG_WEIGHT_W:      weight_w        <= wr_data;
                REG_EPSILON:       epsilon         <= wr_data;
                REG_SINE_AMP:      sine_amp        <= wr_data;
                5'd29: if (wr_data[31:2] == 30'h01004000) tanh_enable[2:1] <= wr_data[1:0];
                REG_SINE_CFG: begin
                    sine_phase_step <= wr_data[7:0];
                    sine_enable     <= wr_data[8];
                    tanh_enable[0]  <= wr_data[9];
                end
                REG_SINE_DEN_MIN:  sine_den_min    <= wr_data;
                REG_LOAD_ADDR: begin
                    load_col_reg <= wr_data[3:0];
                    load_row_reg <= wr_data[7:4];
                end
                REG_LOAD_PHASE:    load_phase_reg    <= wr_data;
                REG_LOAD_FIELD:    load_field_reg    <= wr_data;
                REG_LOAD_COUPLING: load_coupling_reg <= wr_data;
                REG_LOAD_BIAS:     load_bias_reg     <= wr_data;
                REG_READ_ADDR: begin
                    read_col <= wr_data[3:0];
                    read_row <= wr_data[7:4];
                end
                REG_PROG_CTRL: begin
                    if (wr_data[1]) begin
                        prog_done_sticky <= 1'b0;
                        prog_error       <= 1'b0;
                    end
                    if (wr_data[2]) begin
                        prog_busy        <= 1'b0;
                        prog_state       <= PR_IDLE;
                        prog_repeat_left <= 16'd0;
                    end
                    if (wr_data[0]) begin
                        if (!prog_busy && !array_busy && (prog_len != 16'd0) && (prog_len <= prog_loaded_len)) begin
                            prog_busy        <= 1'b1;
                            prog_done_sticky <= 1'b0;
                            prog_error       <= 1'b0;
                            prog_start_idx   <= 16'd0;
                            prog_end_idx     <= prog_len;
                            prog_repeat_left <= 16'd1;
                            prog_idx         <= 16'd0;
                            prog_state       <= PR_LAUNCH;
                        end else begin
                            prog_error <= 1'b1;
                        end
                    end
                end
                REG_PROG_LEN: begin
                    if (!prog_busy) begin
                        // Only completed uploads publish initialized RAM.
                        if (wr_data[15:0] > prog_loaded_len) begin
                            prog_len     <= 0;
                            prog_end_idx <= 0;
                            prog_error   <= 1'b1;
                        end else begin
                            prog_len     <= wr_data[15:0];
                            prog_end_idx <= wr_data[15:0];
                        end
                        prog_start_idx   <= 16'd0;
                        prog_repeat_left <= 16'd1;
                        prog_idx         <= 16'd0;
                        prog_done_sticky <= 1'b0;
                    end else begin
                        prog_error <= 1'b1;
                    end
                end
            endcase
        end
    endtask

    // Register read mux
    reg [31:0] reg_read_val;
    always @* begin
        case (cmd_addr[4:0])
            REG_STATUS:        reg_read_val = {29'd0, array_done_sticky, global_converged, array_busy};
            REG_STEP_COUNT:    reg_read_val = {16'd0, step_count};
            REG_MAX_STEPS:     reg_read_val = {16'd0, max_global_steps};
            REG_OPCODE_CFG:    reg_read_val = {22'd0, dst_sel, src_b_sel, src_a_sel, micro_mode, opcode};
            REG_TYPE_TAG:      reg_read_val = {24'd0, type_tag};
            REG_ITERATIONS:    reg_read_val = {24'd0, iterations};
            REG_WEIGHT_N:      reg_read_val = weight_n;
            REG_WEIGHT_S:      reg_read_val = weight_s;
            REG_WEIGHT_E:      reg_read_val = weight_e;
            REG_WEIGHT_W:      reg_read_val = weight_w;
            REG_EPSILON:       reg_read_val = epsilon;
            REG_SINE_AMP:      reg_read_val = sine_amp;
            5'd29: reg_read_val = 32'h04010000 | tanh_enable[2:1];
            REG_SINE_CFG:      reg_read_val = {22'd0, tanh_enable[0], sine_enable, sine_phase_step};
            REG_SINE_DEN_MIN:  reg_read_val = sine_den_min;
            REG_LOAD_ADDR:     reg_read_val = {24'd0, load_row_reg, load_col_reg};
            REG_LOAD_PHASE:    reg_read_val = load_phase_reg;
            REG_LOAD_FIELD:    reg_read_val = load_field_reg;
            REG_LOAD_COUPLING: reg_read_val = load_coupling_reg;
            REG_LOAD_BIAS:     reg_read_val = load_bias_reg;
            REG_READ_ADDR:     reg_read_val = {24'd0, read_row, read_col};
            REG_READ_PHASE:    reg_read_val = read_state[31:0];
            REG_READ_FIELD:    reg_read_val = read_state[63:32];
            REG_READ_COUPLING: reg_read_val = read_state[95:64];
            REG_READ_BIAS:     reg_read_val = read_state[127:96];
            REG_PROG_CTRL:     reg_read_val = {29'd0, prog_error, prog_done_sticky, prog_busy};
            REG_PROG_LEN:      reg_read_val = {16'd0, prog_len};
            REG_PROG_INDEX:    reg_read_val = {16'd0, prog_idx};
            REG_PROG_CAPS:     reg_read_val = {
                8'd0,
                CAP_TILE_FUSED_EXEC,
                CAP_TILE_READ_BATCH,
                CAP_TILE_LOAD_BATCH,
                CAP_EXEC_BATCH,
                CAP_FUSED_EXEC,
                CAP_PROG_RUNNER,
                CAP_PROG_UPLOAD,
                CAP_BURST_WRITE,
                PROG_DEPTH_U16
            };
            default:           reg_read_val = 32'hDEAD_BEEF;
        endcase
    end

    always @(posedge clk) begin
        if (rst) begin
            mi <= 0;
            proto_state       <= P_IDLE;
            is_write          <= 1'b0;
            cmd_addr          <= 8'd0;
            cmd_wdata         <= 32'd0;
            burst_count       <= 8'd0;
            burst_index       <= 8'd0;
            prog_rx_count     <= 16'd0;
            prog_rx_index     <= 16'd0;
            prog_rx_word      <= 32'd0;
            exec_type_tag     <= 8'd0;
            exec_max_steps    <= 16'd1;
            exec_count        <= 16'd0;
            exec_index        <= 16'd0;
            exec_word         <= 32'd0;
            batch_desc_count  <= 8'd0;
            batch_parse_index <= 8'd0;
            batch_exec_index  <= 8'd0;
            batch_field_byte  <= 4'd0;
            batch_parse_error <= 1'b0;
            batch_tmp_type_tag <= 8'd0;
            batch_tmp_max_steps <= 16'd0;
            batch_tmp_start   <= 16'd0;
            batch_tmp_len     <= 16'd0;
            batch_tmp_repeat  <= 16'd0;
            tile_load_count   <= 8'd0;
            tile_load_index   <= 8'd0;
            tile_load_field_byte <= 5'd0;
            tile_load_addr    <= 8'd0;
            tile_load_phase   <= 32'd0;
            tile_load_field   <= 32'd0;
            tile_load_coupling <= 32'd0;
            tile_load_bias    <= 32'd0;
            tile_exec_type_tag <= 8'd0;
            tile_exec_max_steps <= 16'd0;
            tile_exec_prog_start <= 16'd0;
            tile_exec_prog_len <= 16'd0;
            tile_exec_repeat <= 16'd0;
            tile_read_count   <= 8'd0;
            tile_read_parse_index <= 8'd0;
            tile_read_resp_index <= 8'd0;
            tile_read_lane    <= 2'd0;
            resp_data         <= 32'd0;
            resp_byte_idx     <= 2'd0;
            resp_pending      <= 1'b0;
            tx_data           <= 8'd0;
            tx_start          <= 1'b0;
            array_start       <= 1'b0;
            array_done_sticky <= 1'b0;
            load_en           <= 1'b0;
            max_global_steps  <= 16'd100;
            opcode            <= 3'd0;
            micro_mode        <= 1'b0;
            src_a_sel         <= 2'd0;
            src_b_sel         <= 2'd0;
            dst_sel           <= 2'd0;
            type_tag          <= 8'd0;
            iterations        <= 8'd1;
            weight_n          <= 32'd0;
            weight_s          <= 32'd0;
            weight_e          <= 32'd0;
            weight_w          <= 32'd0;
            epsilon           <= 32'h00000100;  // ~0.004 in Q16.16
            sine_amp          <= 32'd0;
            sine_enable       <= 1'b0;
            sine_phase_step   <= 8'd0;
            sine_den_min      <= 32'h00004000;  // 0.25 in Q16.16
            tanh_enable       <= 1'b0;
            load_phase_reg    <= 32'd0;
            load_field_reg    <= 32'd0;
            load_coupling_reg <= 32'd0;
            load_bias_reg     <= 32'd0;
            load_row_reg      <= 4'd0;
            load_col_reg      <= 4'd0;
            load_row          <= 4'd0;
            load_col          <= 4'd0;
            load_state        <= 128'd0;
            read_row          <= 4'd0;
            read_col          <= 4'd0;
            prog_mem_we       <= 1'b0;
            prog_mem_waddr    <= 16'd0;
            prog_mem_wdata    <= 32'd0;
            prog_mem_raddr    <= 16'd0;
            prog_loaded_len   <= 16'd0;
            prog_len          <= 16'd0;
            prog_start_idx    <= 16'd0;
            prog_end_idx      <= 16'd0;
            prog_repeat_left  <= 16'd0;
            prog_idx          <= 16'd0;
            prog_curr_word    <= 32'd0;
            prog_state        <= PR_IDLE;
            prog_busy         <= 1'b0;
            prog_done_sticky  <= 1'b0;
            prog_error        <= 1'b0;
        end else begin
            // Self-clearing pulses
            array_start <= 1'b0;
            load_en     <= 1'b0;
            tx_start    <= 1'b0;
            prog_mem_we <= 1'b0;

            if (array_done) begin
                array_done_sticky <= 1'b1;
            end

            // ---- Response shift-out machine ----
            // Sends 4 bytes (read) or 1 byte (ACK/NAK) MSB-first.
            if (resp_pending && !tx_busy && !tx_start) begin
                case (resp_byte_idx)
                    2'd0: tx_data <= resp_data[31:24];
                    2'd1: tx_data <= resp_data[23:16];
                    2'd2: tx_data <= resp_data[15:8];
                    2'd3: tx_data <= resp_data[7:0];
                endcase
                tx_start <= 1'b1;
                if (resp_byte_idx == 2'd3) begin
                    resp_pending <= 1'b0;
                end
                resp_byte_idx <= resp_byte_idx + 2'd1;
            end

            // ---- Program runner ----
            if (prog_busy) begin
                case (prog_state)
                    PR_LAUNCH: begin
                        if (!array_busy) begin
                            prog_mem_raddr <= prog_idx;
                            prog_state     <= PR_FETCH;
                        end
                    end

                    PR_FETCH: begin
                        prog_state <= PR_DECODE;
                    end

                    PR_DECODE: begin
                        prog_curr_word  <= prog_mem_rdata;
                        opcode          <= prog_mem_rdata[2:0];
                        micro_mode      <= prog_mem_rdata[3];
                        src_a_sel       <= prog_mem_rdata[5:4];
                        src_b_sel       <= prog_mem_rdata[7:6];
                        dst_sel         <= prog_mem_rdata[9:8];
                        iterations      <= prog_mem_rdata[17:10];
                        sine_enable     <= prog_mem_rdata[18];
                        sine_amp        <= {17'd0, prog_mem_rdata[22:19], 11'd0};
                        sine_phase_step <= prog_mem_rdata[30:23];
                        sine_den_min    <= prog_mem_rdata[31] ? 32'h00008000 : 32'h00004000;

                        array_start       <= 1'b1;
                        array_done_sticky <= 1'b0;
                        prog_state        <= PR_WAIT;
                    end

                    PR_WAIT: begin
                        if (array_done) begin
                            if ((prog_idx + 16'd1) >= prog_end_idx) begin
                                if (prog_repeat_left > 16'd1) begin
                                    prog_repeat_left <= prog_repeat_left - 16'd1;
                                    prog_idx         <= prog_start_idx;
                                    prog_mem_raddr   <= prog_start_idx;
                                    prog_state       <= PR_FETCH;
                                end else begin
                                    prog_busy        <= 1'b0;
                                    prog_done_sticky <= 1'b1;
                                    prog_state       <= PR_IDLE;
                                end
                            end else begin
                                prog_idx   <= prog_idx + 16'd1;
                                prog_mem_raddr <= prog_idx + 16'd1;
                                prog_state <= PR_FETCH;
                            end
                        end
                    end

                    default: begin
                        prog_state <= PR_IDLE;
                    end
                endcase
            end

            // ---- Protocol byte receiver FSM ----
            if (rx_error) begin
                // The receiver suppresses rx_valid on a malformed stop.
                // Cancel payload collection, never cancel an executing program.
                if (proto_state != P_X_WAIT && proto_state != P_Y_WAIT &&
                    proto_state != P_Z_WAIT) proto_state <= P_IDLE;
            end else case (proto_state)
                6'd53: if (!resp_pending) begin
                    queue_word_response(mw);
                    if(mi==23) proto_state<=P_IDLE;
                    else mi<=mi+1'b1;
                end
                P_IDLE: begin
                    if (rx_valid) begin
                        if (rx_data == 8'h76) queue_word_response(status_d);
                        else if (rx_data == 8'h65) queue_word_response(generation_d);
                        else if (rx_data == 8'h56 || (!usable && rx_data != CMD_READ)) begin
                            queue_word_response({24'h483405,7'b0,usable});
                        end else if (rx_data == 8'h4d && !prog_busy && !array_busy && !resp_pending) begin
                            mi <= 0;
                            proto_state <= 6'd53;
                        end else if (rx_data == CMD_WRITE) begin
                            is_write    <= 1'b1;
                            proto_state <= P_ADDR;
                        end else if (rx_data == CMD_READ) begin
                            is_write    <= 1'b0;
                            proto_state <= P_ADDR;
                        end else if (rx_data == CMD_BURST_WRITE) begin
                            proto_state <= P_BCOUNT;
                        end else if (rx_data == CMD_PROG_UPLOAD) begin
                            proto_state <= P_PCOUNT_H;
                        end else if (rx_data == CMD_EXEC_PROGRAM) begin
                            proto_state <= P_X_TYPE;
                        end else if (rx_data == CMD_EXEC_BATCH) begin
                            proto_state <= P_Y_DCOUNT;
                        end else if (rx_data == CMD_TILE_LOAD_BATCH) begin
                            proto_state <= P_L_COUNT;
                        end else if (rx_data == CMD_TILE_READ_BATCH) begin
                            proto_state <= P_Q_COUNT;
                        end else if (rx_data == CMD_TILE_FUSED_EXEC) begin
                            proto_state <= P_Z_COUNT;
                        end
                    end
                end

                P_ADDR: begin
                    if (rx_valid) begin
                        cmd_addr <= rx_data;
                        proto_state <= is_write ? P_WDATA3 : P_RESPOND;
                    end
                end

                P_WDATA3: begin
                    if (rx_valid) begin
                        cmd_wdata[31:24] <= rx_data;
                        proto_state <= P_WDATA2;
                    end
                end

                P_WDATA2: begin
                    if (rx_valid) begin
                        cmd_wdata[23:16] <= rx_data;
                        proto_state <= P_WDATA1;
                    end
                end

                P_WDATA1: begin
                    if (rx_valid) begin
                        cmd_wdata[15:8] <= rx_data;
                        proto_state <= P_WDATA0;
                    end
                end

                P_WDATA0: begin
                    if (rx_valid) begin
                        apply_register_write(cmd_addr, full_wdata);
                        queue_single_byte_response(RESP_ACK);
                        proto_state <= P_IDLE;
                    end
                end

                P_RESPOND: begin
                    queue_word_response(reg_read_val);
                    proto_state <= P_IDLE;
                end

                P_BCOUNT: begin
                    if (rx_valid) begin
                        burst_count <= rx_data;
                        burst_index <= 8'd0;
                        if (rx_data == 8'd0) begin
                            queue_single_byte_response(RESP_NAK);
                            proto_state <= P_IDLE;
                        end else begin
                            proto_state <= P_BADDR;
                        end
                    end
                end

                P_BADDR: begin
                    if (rx_valid) begin
                        cmd_addr    <= rx_data;
                        proto_state <= P_BDATA3;
                    end
                end

                P_BDATA3: begin
                    if (rx_valid) begin
                        cmd_wdata[31:24] <= rx_data;
                        proto_state <= P_BDATA2;
                    end
                end

                P_BDATA2: begin
                    if (rx_valid) begin
                        cmd_wdata[23:16] <= rx_data;
                        proto_state <= P_BDATA1;
                    end
                end

                P_BDATA1: begin
                    if (rx_valid) begin
                        cmd_wdata[15:8] <= rx_data;
                        proto_state <= P_BDATA0;
                    end
                end

                P_BDATA0: begin
                    if (rx_valid) begin
                        apply_register_write(cmd_addr, full_wdata);
                        if ((burst_index + 8'd1) >= burst_count) begin
                            queue_single_byte_response(RESP_ACK);
                            proto_state <= P_IDLE;
                        end else begin
                            burst_index <= burst_index + 8'd1;
                            proto_state <= P_BADDR;
                        end
                    end
                end

                P_PCOUNT_H: begin
                    if (rx_valid) begin
                        prog_rx_count[15:8] <= rx_data;
                        proto_state <= P_PCOUNT_L;
                    end
                end

                P_PCOUNT_L: begin
                    if (rx_valid) begin
                        prog_rx_count[7:0] <= rx_data;
                        prog_rx_index      <= 16'd0;
                        if (prog_busy) begin
                            prog_error <= 1'b1;
                            queue_single_byte_response(RESP_NAK);
                            proto_state <= P_IDLE;
                        end else if (({prog_rx_count[15:8], rx_data} == 16'd0) ||
                                     ({prog_rx_count[15:8], rx_data} > PROG_DEPTH_U16)) begin
                            prog_error <= 1'b1;
                            queue_single_byte_response(RESP_NAK);
                            proto_state <= P_IDLE;
                        end else begin
                            prog_loaded_len <= 0;
                            prog_len <= 0;
                            proto_state <= P_PDATA3;
                        end
                    end
                end

                P_PDATA3: begin
                    if (rx_valid) begin
                        prog_rx_word[31:24] <= rx_data;
                        proto_state <= P_PDATA2;
                    end
                end

                P_PDATA2: begin
                    if (rx_valid) begin
                        prog_rx_word[23:16] <= rx_data;
                        proto_state <= P_PDATA1;
                    end
                end

                P_PDATA1: begin
                    if (rx_valid) begin
                        prog_rx_word[15:8] <= rx_data;
                        proto_state <= P_PDATA0;
                    end
                end

                P_PDATA0: begin
                    if (rx_valid) begin
                        prog_mem_we    <= 1'b1;
                        prog_mem_waddr <= prog_rx_index;
                        prog_mem_wdata <= full_prog_word;

                        if ((prog_rx_index + 16'd1) >= prog_rx_count) begin
                            prog_loaded_len   <= prog_rx_count;
                            prog_len          <= prog_rx_count;
                            prog_start_idx    <= 16'd0;
                            prog_end_idx      <= prog_rx_count;
                            prog_repeat_left  <= 16'd1;
                            prog_idx          <= 16'd0;
                            prog_done_sticky  <= 1'b0;
                            queue_single_byte_response(RESP_ACK);
                            proto_state <= P_IDLE;
                        end else begin
                            prog_rx_index <= prog_rx_index + 16'd1;
                            proto_state <= P_PDATA3;
                        end
                    end
                end

                P_X_TYPE: begin
                    if (rx_valid) begin
                        exec_type_tag <= rx_data;
                        proto_state   <= P_X_MAX_H;
                    end
                end

                P_X_MAX_H: begin
                    if (rx_valid) begin
                        exec_max_steps[15:8] <= rx_data;
                        proto_state <= P_X_MAX_L;
                    end
                end

                P_X_MAX_L: begin
                    if (rx_valid) begin
                        exec_max_steps[7:0] <= rx_data;
                        proto_state <= P_X_COUNT_H;
                    end
                end

                P_X_COUNT_H: begin
                    if (rx_valid) begin
                        exec_count[15:8] <= rx_data;
                        proto_state <= P_X_COUNT_L;
                    end
                end

                P_X_COUNT_L: begin
                    if (rx_valid) begin
                        exec_count[7:0] <= rx_data;
                        exec_index      <= 16'd0;
                        if (({exec_count[15:8], rx_data} == 16'd0) ||
                            ({exec_count[15:8], rx_data} > PROG_DEPTH_U16)) begin
                            prog_error        <= 1'b1;
                            prog_done_sticky  <= 1'b0;
                            array_done_sticky <= 1'b0;
                            queue_word_response({step_count, 12'd0, 1'b1, 1'b0, global_converged, array_busy});
                            proto_state <= P_IDLE;
                        end else if (prog_busy || array_busy) begin
                            prog_error        <= 1'b1;
                            prog_done_sticky  <= 1'b0;
                            array_done_sticky <= 1'b0;
                            queue_word_response({step_count, 12'd0, 1'b1, 1'b0, global_converged, array_busy});
                            proto_state <= P_IDLE;
                        end else begin
                            prog_loaded_len <= 0;
                            prog_len <= 0;
                            proto_state <= P_X_DATA3;
                        end
                    end
                end

                P_X_DATA3: begin
                    if (rx_valid) begin
                        exec_word[31:24] <= rx_data;
                        proto_state <= P_X_DATA2;
                    end
                end

                P_X_DATA2: begin
                    if (rx_valid) begin
                        exec_word[23:16] <= rx_data;
                        proto_state <= P_X_DATA1;
                    end
                end

                P_X_DATA1: begin
                    if (rx_valid) begin
                        exec_word[15:8] <= rx_data;
                        proto_state <= P_X_DATA0;
                    end
                end

                P_X_DATA0: begin
                    if (rx_valid) begin
                        prog_mem_we    <= 1'b1;
                        prog_mem_waddr <= exec_index;
                        prog_mem_wdata <= full_exec_word;

                        if ((exec_index + 16'd1) >= exec_count) begin
                            type_tag          <= exec_type_tag;
                            max_global_steps  <= (exec_max_steps == 16'd0) ? 16'd1 : exec_max_steps;
                            prog_loaded_len   <= exec_count;
                            prog_len          <= exec_count;
                            prog_start_idx    <= 16'd0;
                            prog_end_idx      <= exec_count;
                            prog_repeat_left  <= 16'd1;
                            prog_idx          <= 16'd0;
                            prog_done_sticky  <= 1'b0;
                            prog_error        <= 1'b0;
                            array_done_sticky <= 1'b0;
                            prog_busy         <= 1'b1;
                            prog_state        <= PR_LAUNCH;
                            proto_state       <= P_X_WAIT;
                        end else begin
                            exec_index <= exec_index + 16'd1;
                            proto_state <= P_X_DATA3;
                        end
                    end
                end

                P_X_WAIT: begin
                    if (!prog_busy) begin
                        queue_word_response({step_count, 12'd0, prog_error, array_done_sticky, global_converged, array_busy});
                        proto_state <= P_IDLE;
                    end
                end

                P_Y_DCOUNT: begin
                    if (rx_valid) begin
                        batch_desc_count  <= rx_data;
                        batch_parse_index <= 8'd0;
                        batch_exec_index  <= 8'd0;
                        batch_field_byte  <= 4'd0;
                        batch_parse_error <= 1'b0;
                        if ((rx_data == 8'd0) || (rx_data > BATCH_DEPTH_U8) || prog_busy || array_busy) begin
                            prog_error        <= 1'b1;
                            prog_done_sticky  <= 1'b0;
                            array_done_sticky <= 1'b0;
                            queue_word_response({step_count, 12'd0, 1'b1, 1'b0, global_converged, array_busy});
                            proto_state <= P_IDLE;
                        end else begin
                            proto_state <= P_Y_DATA;
                        end
                    end
                end

                P_Y_DATA: begin
                    if (rx_valid) begin
                        case (batch_field_byte)
                            4'd0: begin
                                batch_tmp_type_tag <= rx_data;
                                batch_field_byte   <= 4'd1;
                            end
                            4'd1: begin
                                batch_tmp_max_steps[15:8] <= rx_data;
                                batch_field_byte          <= 4'd2;
                            end
                            4'd2: begin
                                batch_tmp_max_steps[7:0] <= rx_data;
                                batch_field_byte         <= 4'd3;
                            end
                            4'd3: begin
                                batch_tmp_start[15:8] <= rx_data;
                                batch_field_byte      <= 4'd4;
                            end
                            4'd4: begin
                                batch_tmp_start[7:0] <= rx_data;
                                batch_field_byte     <= 4'd5;
                            end
                            4'd5: begin
                                batch_tmp_len[15:8] <= rx_data;
                                batch_field_byte    <= 4'd6;
                            end
                            4'd6: begin
                                batch_tmp_len[7:0] <= rx_data;
                                batch_field_byte   <= 4'd7;
                            end
                            4'd7: begin
                                batch_tmp_repeat[15:8] <= rx_data;
                                batch_field_byte       <= 4'd8;
                            end
                            4'd8: begin
                                batch_type_mem[batch_parse_index]   <= batch_tmp_type_tag;
                                batch_max_mem[batch_parse_index]    <= batch_tmp_max_steps;
                                batch_start_mem[batch_parse_index]  <= batch_tmp_start;
                                batch_len_mem[batch_parse_index]    <= batch_tmp_len;
                                batch_repeat_mem[batch_parse_index] <= full_batch_repeat;

                                if ((batch_tmp_len == 16'd0) ||
                                    (full_batch_repeat == 16'd0) ||
                                    (batch_tmp_end_idx > {1'b0, PROG_DEPTH_U16}) ||
                                    (batch_tmp_end_idx > {1'b0, prog_loaded_len})) begin
                                    batch_parse_error <= 1'b1;
                                end

                                if ((batch_parse_index + 8'd1) >= batch_desc_count) begin
                                    if (batch_parse_error ||
                                        (batch_tmp_len == 16'd0) ||
                                        (full_batch_repeat == 16'd0) ||
                                        (batch_tmp_end_idx > {1'b0, PROG_DEPTH_U16}) ||
                                        (batch_tmp_end_idx > {1'b0, prog_loaded_len})) begin
                                        prog_error        <= 1'b1;
                                        prog_done_sticky  <= 1'b0;
                                        array_done_sticky <= 1'b0;
                                        queue_word_response({step_count, 12'd0, 1'b1, 1'b0, global_converged, array_busy});
                                        proto_state <= P_IDLE;
                                    end else begin
                                        batch_exec_index <= 8'd0;

                                        if (batch_desc_count == 8'd1) begin
                                            type_tag         <= batch_tmp_type_tag;
                                            max_global_steps <= (batch_tmp_max_steps == 16'd0) ? 16'd1 : batch_tmp_max_steps;
                                            prog_start_idx   <= batch_tmp_start;
                                            prog_len         <= batch_tmp_len;
                                            prog_end_idx     <= batch_tmp_start + batch_tmp_len;
                                            prog_repeat_left <= full_batch_repeat;
                                            prog_idx         <= batch_tmp_start;
                                        end else begin
                                            type_tag         <= batch_type_mem[0];
                                            max_global_steps <= (batch_max_mem[0] == 16'd0) ? 16'd1 : batch_max_mem[0];
                                            prog_start_idx   <= batch_start_mem[0];
                                            prog_len         <= batch_len_mem[0];
                                            prog_end_idx     <= batch_start_mem[0] + batch_len_mem[0];
                                            prog_repeat_left <= batch_repeat_mem[0];
                                            prog_idx         <= batch_start_mem[0];
                                        end

                                        prog_done_sticky  <= 1'b0;
                                        prog_error        <= 1'b0;
                                        array_done_sticky <= 1'b0;
                                        prog_busy         <= 1'b1;
                                        prog_state        <= PR_LAUNCH;
                                        proto_state       <= P_Y_WAIT;
                                    end
                                end else begin
                                    batch_parse_index <= batch_parse_index + 8'd1;
                                    batch_field_byte  <= 4'd0;
                                end
                            end
                        endcase
                    end
                end

                P_Y_WAIT: begin
                    if (!prog_busy) begin
                        if (prog_error) begin
                            queue_word_response({step_count, 12'd0, 1'b1, array_done_sticky, global_converged, array_busy});
                            proto_state <= P_IDLE;
                        end else if ((batch_exec_index + 8'd1) >= batch_desc_count) begin
                            queue_word_response({step_count, 12'd0, 1'b0, array_done_sticky, global_converged, array_busy});
                            proto_state <= P_IDLE;
                        end else begin
                            batch_exec_index <= batch_exec_index + 8'd1;

                            type_tag         <= batch_type_mem[batch_exec_index + 8'd1];
                            max_global_steps <= (batch_max_mem[batch_exec_index + 8'd1] == 16'd0) ?
                                                16'd1 : batch_max_mem[batch_exec_index + 8'd1];
                            prog_start_idx   <= batch_start_mem[batch_exec_index + 8'd1];
                            prog_len         <= batch_len_mem[batch_exec_index + 8'd1];
                            prog_end_idx     <= batch_start_mem[batch_exec_index + 8'd1] +
                                                batch_len_mem[batch_exec_index + 8'd1];
                            prog_repeat_left <= batch_repeat_mem[batch_exec_index + 8'd1];
                            prog_idx         <= batch_start_mem[batch_exec_index + 8'd1];

                            prog_done_sticky  <= 1'b0;
                            prog_error        <= 1'b0;
                            array_done_sticky <= 1'b0;
                            prog_busy         <= 1'b1;
                            prog_state        <= PR_LAUNCH;
                        end
                    end
                end

                P_L_COUNT: begin
                    if (rx_valid) begin
                        tile_load_count      <= rx_data;
                        tile_load_index      <= 8'd0;
                        tile_load_field_byte <= 5'd0;
                        if ((rx_data == 8'd0) || prog_busy || array_busy) begin
                            queue_single_byte_response(RESP_NAK);
                            proto_state <= P_IDLE;
                        end else begin
                            proto_state <= P_L_DATA;
                        end
                    end
                end

                P_L_DATA: begin
                    if (rx_valid) begin
                        case (tile_load_field_byte)
                            5'd0: begin
                                tile_load_addr <= rx_data;
                                tile_load_field_byte <= 5'd1;
                            end
                            5'd1: begin
                                tile_load_phase[31:24] <= rx_data;
                                tile_load_field_byte <= 5'd2;
                            end
                            5'd2: begin
                                tile_load_phase[23:16] <= rx_data;
                                tile_load_field_byte <= 5'd3;
                            end
                            5'd3: begin
                                tile_load_phase[15:8] <= rx_data;
                                tile_load_field_byte <= 5'd4;
                            end
                            5'd4: begin
                                tile_load_phase <= full_tile_load_phase;
                                tile_load_field_byte <= 5'd5;
                            end
                            5'd5: begin
                                tile_load_field[31:24] <= rx_data;
                                tile_load_field_byte <= 5'd6;
                            end
                            5'd6: begin
                                tile_load_field[23:16] <= rx_data;
                                tile_load_field_byte <= 5'd7;
                            end
                            5'd7: begin
                                tile_load_field[15:8] <= rx_data;
                                tile_load_field_byte <= 5'd8;
                            end
                            5'd8: begin
                                tile_load_field <= full_tile_load_field;
                                tile_load_field_byte <= 5'd9;
                            end
                            5'd9: begin
                                tile_load_coupling[31:24] <= rx_data;
                                tile_load_field_byte <= 5'd10;
                            end
                            5'd10: begin
                                tile_load_coupling[23:16] <= rx_data;
                                tile_load_field_byte <= 5'd11;
                            end
                            5'd11: begin
                                tile_load_coupling[15:8] <= rx_data;
                                tile_load_field_byte <= 5'd12;
                            end
                            5'd12: begin
                                tile_load_coupling <= full_tile_load_coupling;
                                tile_load_field_byte <= 5'd13;
                            end
                            5'd13: begin
                                tile_load_bias[31:24] <= rx_data;
                                tile_load_field_byte <= 5'd14;
                            end
                            5'd14: begin
                                tile_load_bias[23:16] <= rx_data;
                                tile_load_field_byte <= 5'd15;
                            end
                            5'd15: begin
                                tile_load_bias[15:8] <= rx_data;
                                tile_load_field_byte <= 5'd16;
                            end
                            5'd16: begin
                                tile_load_bias <= full_tile_load_bias;
                                load_row <= tile_load_addr[7:4];
                                load_col <= tile_load_addr[3:0];
                                load_state <= {full_tile_load_bias, tile_load_coupling, tile_load_field, tile_load_phase};
                                load_en <= 1'b1;
                                if ((tile_load_index + 8'd1) >= tile_load_count) begin
                                    queue_single_byte_response(RESP_ACK);
                                    proto_state <= P_IDLE;
                                end else begin
                                    tile_load_index <= tile_load_index + 8'd1;
                                    tile_load_field_byte <= 5'd0;
                                end
                            end
                            default: begin
                                tile_load_field_byte <= 5'd0;
                            end
                        endcase
                    end
                end

                P_Q_COUNT: begin
                    if (rx_valid) begin
                        tile_read_count <= rx_data;
                        tile_read_parse_index <= 8'd0;
                        tile_read_resp_index <= 8'd0;
                        tile_read_lane <= 2'd0;
                        if ((rx_data == 8'd0) || prog_busy || array_busy) begin
                            queue_single_byte_response(RESP_NAK);
                            proto_state <= P_IDLE;
                        end else begin
                            proto_state <= P_Q_ADDR;
                        end
                    end
                end

                P_Q_ADDR: begin
                    if (rx_valid) begin
                        tile_read_addr_mem[tile_read_parse_index] <= rx_data;
                        if ((tile_read_parse_index + 8'd1) >= tile_read_count) begin
                            tile_read_resp_index <= 8'd0;
                            tile_read_lane <= 2'd0;
                            proto_state <= P_Q_ACK;
                        end else begin
                            tile_read_parse_index <= tile_read_parse_index + 8'd1;
                        end
                    end
                end

                P_Q_ACK: begin
                    if (!resp_pending) begin
                        queue_single_byte_response(RESP_ACK);
                        proto_state <= P_Q_PREP;
                    end
                end

                P_Q_PREP: begin
                    if (!resp_pending) begin
                        read_row <= tile_read_addr_mem[tile_read_resp_index][7:4];
                        read_col <= tile_read_addr_mem[tile_read_resp_index][3:0];
                        tile_read_lane <= 2'd0;
                        proto_state <= P_Q_SEND;
                    end
                end

                P_Q_SEND: begin
                    if (!resp_pending) begin
                        case (tile_read_lane)
                            2'd0: begin
                                queue_word_response(read_state[31:0]);
                                tile_read_lane <= 2'd1;
                            end
                            2'd1: begin
                                queue_word_response(read_state[63:32]);
                                tile_read_lane <= 2'd2;
                            end
                            2'd2: begin
                                queue_word_response(read_state[95:64]);
                                tile_read_lane <= 2'd3;
                            end
                            default: begin
                                queue_word_response(read_state[127:96]);
                                if ((tile_read_resp_index + 8'd1) >= tile_read_count) begin
                                    proto_state <= P_IDLE;
                                end else begin
                                    tile_read_resp_index <= tile_read_resp_index + 8'd1;
                                    proto_state <= P_Q_PREP;
                                end
                            end
                        endcase
                    end
                end

                P_Z_COUNT: begin
                    if (rx_valid) begin
                        tile_load_count      <= rx_data;
                        tile_read_count      <= rx_data;
                        tile_load_index      <= 8'd0;
                        tile_load_field_byte <= 5'd0;
                        tile_read_resp_index <= 8'd0;
                        tile_read_lane       <= 2'd0;
                        if ((rx_data == 8'd0) || prog_busy || array_busy) begin
                            prog_error        <= 1'b1;
                            prog_done_sticky  <= 1'b0;
                            array_done_sticky <= 1'b0;
                            queue_word_response({step_count, 12'd0, 1'b1, 1'b0, global_converged, array_busy});
                            proto_state <= P_IDLE;
                        end else begin
                            proto_state <= P_Z_TYPE;
                        end
                    end
                end

                P_Z_TYPE: begin
                    if (rx_valid) begin
                        tile_exec_type_tag <= rx_data;
                        proto_state <= P_Z_MAX_H;
                    end
                end

                P_Z_MAX_H: begin
                    if (rx_valid) begin
                        tile_exec_max_steps[15:8] <= rx_data;
                        proto_state <= P_Z_MAX_L;
                    end
                end

                P_Z_MAX_L: begin
                    if (rx_valid) begin
                        tile_exec_max_steps[7:0] <= rx_data;
                        proto_state <= P_Z_START_H;
                    end
                end

                P_Z_START_H: begin
                    if (rx_valid) begin
                        tile_exec_prog_start[15:8] <= rx_data;
                        proto_state <= P_Z_START_L;
                    end
                end

                P_Z_START_L: begin
                    if (rx_valid) begin
                        tile_exec_prog_start[7:0] <= rx_data;
                        proto_state <= P_Z_LEN_H;
                    end
                end

                P_Z_LEN_H: begin
                    if (rx_valid) begin
                        tile_exec_prog_len[15:8] <= rx_data;
                        proto_state <= P_Z_LEN_L;
                    end
                end

                P_Z_LEN_L: begin
                    if (rx_valid) begin
                        tile_exec_prog_len[7:0] <= rx_data;
                        proto_state <= P_Z_REP_H;
                    end
                end

                P_Z_REP_H: begin
                    if (rx_valid) begin
                        tile_exec_repeat[15:8] <= rx_data;
                        proto_state <= P_Z_REP_L;
                    end
                end

                P_Z_REP_L: begin
                    if (rx_valid) begin
                        tile_exec_repeat <= full_tile_exec_repeat;
                        if ((tile_exec_prog_len == 16'd0) ||
                            (full_tile_exec_repeat == 16'd0) ||
                            (tile_exec_end_idx_w > {1'b0, PROG_DEPTH_U16}) ||
                            (tile_exec_end_idx_w > {1'b0, prog_loaded_len})) begin
                            prog_error        <= 1'b1;
                            prog_done_sticky  <= 1'b0;
                            array_done_sticky <= 1'b0;
                            queue_word_response({step_count, 12'd0, 1'b1, 1'b0, global_converged, array_busy});
                            proto_state <= P_IDLE;
                        end else begin
                            proto_state <= P_Z_DATA;
                        end
                    end
                end

                P_Z_DATA: begin
                    if (rx_valid) begin
                        case (tile_load_field_byte)
                            5'd0: begin
                                tile_load_addr <= rx_data;
                                tile_load_field_byte <= 5'd1;
                            end
                            5'd1: begin
                                tile_load_phase[31:24] <= rx_data;
                                tile_load_field_byte <= 5'd2;
                            end
                            5'd2: begin
                                tile_load_phase[23:16] <= rx_data;
                                tile_load_field_byte <= 5'd3;
                            end
                            5'd3: begin
                                tile_load_phase[15:8] <= rx_data;
                                tile_load_field_byte <= 5'd4;
                            end
                            5'd4: begin
                                tile_load_phase <= full_tile_load_phase;
                                tile_load_field_byte <= 5'd5;
                            end
                            5'd5: begin
                                tile_load_field[31:24] <= rx_data;
                                tile_load_field_byte <= 5'd6;
                            end
                            5'd6: begin
                                tile_load_field[23:16] <= rx_data;
                                tile_load_field_byte <= 5'd7;
                            end
                            5'd7: begin
                                tile_load_field[15:8] <= rx_data;
                                tile_load_field_byte <= 5'd8;
                            end
                            5'd8: begin
                                tile_load_field <= full_tile_load_field;
                                tile_load_field_byte <= 5'd9;
                            end
                            5'd9: begin
                                tile_load_coupling[31:24] <= rx_data;
                                tile_load_field_byte <= 5'd10;
                            end
                            5'd10: begin
                                tile_load_coupling[23:16] <= rx_data;
                                tile_load_field_byte <= 5'd11;
                            end
                            5'd11: begin
                                tile_load_coupling[15:8] <= rx_data;
                                tile_load_field_byte <= 5'd12;
                            end
                            5'd12: begin
                                tile_load_coupling <= full_tile_load_coupling;
                                tile_load_field_byte <= 5'd13;
                            end
                            5'd13: begin
                                tile_load_bias[31:24] <= rx_data;
                                tile_load_field_byte <= 5'd14;
                            end
                            5'd14: begin
                                tile_load_bias[23:16] <= rx_data;
                                tile_load_field_byte <= 5'd15;
                            end
                            5'd15: begin
                                tile_load_bias[15:8] <= rx_data;
                                tile_load_field_byte <= 5'd16;
                            end
                            5'd16: begin
                                tile_load_bias <= full_tile_load_bias;
                                tile_read_addr_mem[tile_load_index] <= tile_load_addr;
                                load_row <= tile_load_addr[7:4];
                                load_col <= tile_load_addr[3:0];
                                load_state <= {full_tile_load_bias, tile_load_coupling, tile_load_field, tile_load_phase};
                                load_en <= 1'b1;

                                if ((tile_load_index + 8'd1) >= tile_load_count) begin
                                    type_tag         <= tile_exec_type_tag;
                                    max_global_steps <= (tile_exec_max_steps == 16'd0) ? 16'd1 : tile_exec_max_steps;
                                    prog_start_idx   <= tile_exec_prog_start;
                                    prog_len         <= tile_exec_prog_len;
                                    prog_end_idx     <= tile_exec_prog_start + tile_exec_prog_len;
                                    prog_repeat_left <= tile_exec_repeat;
                                    prog_idx         <= tile_exec_prog_start;
                                    prog_done_sticky <= 1'b0;
                                    prog_error       <= 1'b0;
                                    array_done_sticky <= 1'b0;
                                    prog_busy        <= 1'b1;
                                    prog_state       <= PR_LAUNCH;
                                    tile_read_resp_index <= 8'd0;
                                    tile_read_lane <= 2'd0;
                                    proto_state <= P_Z_WAIT;
                                end else begin
                                    tile_load_index <= tile_load_index + 8'd1;
                                    tile_load_field_byte <= 5'd0;
                                end
                            end
                            default: begin
                                tile_load_field_byte <= 5'd0;
                            end
                        endcase
                    end
                end

                P_Z_WAIT: begin
                    if (!prog_busy) begin
                        if (prog_error) begin
                            queue_word_response({step_count, 12'd0, 1'b1, array_done_sticky, global_converged, array_busy});
                            proto_state <= P_IDLE;
                        end else begin
                            queue_word_response({step_count, 12'd0, 1'b0, array_done_sticky, global_converged, array_busy});
                            tile_read_resp_index <= 8'd0;
                            tile_read_lane <= 2'd0;
                            proto_state <= P_Z_PREP;
                        end
                    end
                end

                P_Z_PREP: begin
                    if (!resp_pending) begin
                        read_row <= tile_read_addr_mem[tile_read_resp_index][7:4];
                        read_col <= tile_read_addr_mem[tile_read_resp_index][3:0];
                        tile_read_lane <= 2'd0;
                        proto_state <= P_Z_SEND;
                    end
                end

                P_Z_SEND: begin
                    if (!resp_pending) begin
                        case (tile_read_lane)
                            2'd0: begin
                                queue_word_response(read_state[31:0]);
                                tile_read_lane <= 2'd1;
                            end
                            2'd1: begin
                                queue_word_response(read_state[63:32]);
                                tile_read_lane <= 2'd2;
                            end
                            2'd2: begin
                                queue_word_response(read_state[95:64]);
                                tile_read_lane <= 2'd3;
                            end
                            default: begin
                                queue_word_response(read_state[127:96]);
                                if ((tile_read_resp_index + 8'd1) >= tile_read_count) begin
                                    proto_state <= P_IDLE;
                                end else begin
                                    tile_read_resp_index <= tile_read_resp_index + 8'd1;
                                    proto_state <= P_Z_PREP;
                                end
                            end
                        endcase
                    end
                end

                default: begin
                    proto_state <= P_IDLE;
                end
            endcase
        end
    end

    // Program storage is intentionally clocked in a separate non-reset always block
    // so Vivado can infer block RAM instead of distributing storage into LUT fabric.
    always @(posedge clk) begin
        if (prog_mem_we) begin
            prog_mem[prog_mem_waddr] <= prog_mem_wdata;
        end
        prog_mem_rdata <= prog_mem[prog_mem_raddr];
    end
endmodule
`default_nettype wire
