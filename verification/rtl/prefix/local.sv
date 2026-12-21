module multiply(input clk,input signed [31:0] x,y,input choose);
wire signed [31:0] result,special;
q16_16_multiplier_pipe g(clk,x,y,result),r(clk,x,choose?32'sd65536:32'sd0,special);
reg valid=0;
reg signed [31:0] expected,unit;
wire signed [63:0] scaled=($signed(x)*$signed(y))>>>16;
always @(posedge clk)begin
 valid<=1;
 expected<=scaled>64'sd2147483647 ? 32'sh7fffffff : scaled< -64'sd2147483648 ? 32'sh80000000 : scaled[31:0];
 unit<=choose?x:0;
 if(valid)begin
  assert(special==unit);
  assert(result==expected);
 end
end
endmodule

module single(input clk);
(* anyconst *) reg [31:0] p,b,n,old;
(* anyconst *) reg mask;
(* anyconst *) reg [1:0] cmd;
wire mul=cmd==0,copy=cmd==1;
wire [31:0] field=mask?65536:0;
wire signed [33:0] z=$signed(p)+$signed(b);
wire [31:0] y=mul?(mask?p:0):copy?n:
 z>34'sd2147483647 ?32'h7fffffff:z< -34'sd2147483648 ?32'h80000000:z[31:0];
reg [4:0] t=0;
wire [127:0] init={b,old,field,p};
wire [127:0] out;
wire done,busy;
tcfp_core_tile tile(.clk(clk),.rst(t==0),.load_en(t==1),.load_state(init),.step_start(t==2),
.keep_field(1'b0),.coupling_active(1'b1),.coupling_in(n),.type_tag(8'b0),.iterations(8'd1),
.micro_mode(1'b1),.src_a_sel(copy?2'd2:2'd0),.src_b_sel(mul?2'd1:copy?2'd0:2'd3),
.opcode(mul?3'd2:copy?3'd3:3'd0),.dst_sel(2'b0),.sine_enable(1'b0),.sine_amp(0),
.sine_phase_step(8'd0),.sine_den_min(32'd16384),.epsilon(0),.state_out(out),.busy(busy),.done(done));
wire [4:0] commit=mul?12:11;
always @(posedge clk)begin
 if(t<16)t<=t+1;
 if(t>=2)begin
   assert(done==(t==commit));
   if(t<=commit)assert(out==init);
   else assert(out=={b,n,field,y});
 end
 cover(t==14 && mul && mask && out[31:0]==32'h80000000);
 cover(t==14 && copy && p!=n);
 cover(t==14 && cmd==2 && z>34'sd2147483647);
end
endmodule
