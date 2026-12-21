module mapped;
reg clk=0,rst=1,rx_valid=0;
reg [7:0] rx_data;
wire rx_error=0,tx_busy=0;wire tx_start;
wire [7:0] tx_data;
always #5 clk=!clk;
task tick;begin @(negedge clk);end endtask
    wire        array_start, array_busy, array_done, global_converged;
    wire [15:0] step_count, max_global_steps;
    wire [2:0]  opcode;
    wire        micro_mode;
    wire [1:0]  src_a_sel, src_b_sel, dst_sel;
    wire [7:0]  type_tag, iterations;
    wire signed [31:0] weight_n, weight_s, weight_e, weight_w;
    wire signed [31:0] epsilon, sine_amp, sine_den_min;
    wire        sine_enable, load_en; wire [2:0] tanh_enable;
    wire [7:0]  sine_phase_step;
    wire [3:0]  load_row, load_col, read_row, read_col;
    wire [127:0] load_state, read_state;

    tcfp_cmd_interface u_cmd (
        .clk(clk), .rst(rst),
        .rx_data(rx_data), .rx_valid(rx_valid), .rx_error(rx_error),
        .tx_data(tx_data), .tx_start(tx_start), .tx_busy(tx_busy),
        .array_start(array_start), .array_busy(array_busy),
        .array_done(array_done), .global_converged(global_converged),
        .step_count(step_count), .max_global_steps(max_global_steps),
        .opcode(opcode), .micro_mode(micro_mode),
        .src_a_sel(src_a_sel), .src_b_sel(src_b_sel), .dst_sel(dst_sel),
        .type_tag(type_tag), .iterations(iterations),
        .weight_n(weight_n), .weight_s(weight_s),
        .weight_e(weight_e), .weight_w(weight_w),
        .epsilon(epsilon), .sine_amp(sine_amp),
        .sine_enable(sine_enable), .sine_phase_step(sine_phase_step),
        .sine_den_min(sine_den_min), .tanh_enable(tanh_enable),
        .load_en(load_en), .load_row(load_row), .load_col(load_col),
        .load_state(load_state), .read_row(read_row), .read_col(read_col),
        .read_state(read_state)
    );

    // 7x7 toroidal array — 49 tiles, ~686/740 DSPs on xc7a200t
    tcfp_toroidal_array #(
        .ROWS(7),
        .COLS(7)
    ) u_array (
        .clk(clk), .rst(rst),
        .array_start(array_start), .max_global_steps(max_global_steps),
        .weight_n(weight_n), .weight_s(weight_s),
        .weight_e(weight_e), .weight_w(weight_w),
        .type_tag(type_tag), .opcode(opcode),
        .iterations(iterations), .micro_mode(micro_mode),
        .src_a_sel(src_a_sel), .src_b_sel(src_b_sel), .dst_sel(dst_sel),
        .sine_enable(sine_enable), .sine_amp(sine_amp),
        .sine_phase_step(sine_phase_step), .sine_den_min(sine_den_min),
        .epsilon(epsilon), .tanh_enable(tanh_enable),
        .load_en(load_en), .load_row(load_row), .load_col(load_col),
        .load_state(load_state), .read_row(read_row), .read_col(read_col),
        .read_state(read_state), .array_done(array_done),
        .array_busy(array_busy), .global_converged(global_converged),
        .step_count(step_count)
    );
integer t=0,i,j,k,l,n,b,f,rc;
always @(negedge clk)begin
 t=t+1;
 if(array_start)$display("launch %d",t);
 if(array_done)begin
 $write("done %d",t);
 for(j=0;j<49;j=j+1)$write(" %h",u_array.tile_state_out[j]);
 $display("");
 end
 if(tx_start)$display("tx %h",tx_data);
end
initial begin
 f=$fopen("mapped.in","r");
 while($fscanf(f,"%d",n)==1)begin
 rst=1;tick;tick;rst=0;tick;$display("begin %d",n);
 for(i=0;i<5;i=i+1)begin
 if($fscanf(f,"%d",l)!=1)$fatal;
 for(k=0;k<l;k=k+1)begin
 if($fscanf(f,"%d",b)!=1)$fatal;
 rx_data=b;rx_valid=1;tick;rx_valid=0;repeat(3)tick;
 end
 repeat(12)tick;
 if(i==3)begin repeat(8000)tick;end
 if(i==4)begin repeat(4000)tick;end
 end
 end
 $finish;
end
endmodule
