module check(input clk,rst,start,mode,input signed [31:0] x,y,z,w,a,b,c,d);
wire signed [31:0] sum,out;
wire done;
q16_16_adder ad(x,y,sum);
wire signed [33:0] total=$signed(x)+$signed(y);
wire signed [33:0] upper=2147483647,lower=-34'sd2147483648;
wire signed [33:0] spec=total>upper?upper:total<lower?lower:total;
always @* assert($signed(sum)==spec);
tcfp_coupling_unit #(.SOURCE_TANH(1)) dut(clk,rst,start,x,y,z,w,a,b,c,d,mode,out,done);
reg valid=0;
reg [6:0] elapsed;
wire adjust_busy=|elapsed[5:0];
always @(posedge clk) begin
 if(rst) begin valid<=1; elapsed<=0; end
 else if(valid) elapsed<={elapsed[5:0],start && !adjust_busy};
 if(valid) begin
   assert(done==elapsed[6]);
   cover(done && start && !rst);
`ifdef WRONG
   assert(!done);
`endif
 end
end
endmodule
