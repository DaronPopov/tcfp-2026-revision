module shift(input clk,input [31:0] north,south,east,west);
reg [3:0] edge_no=0;
reg [31:0] sampled;
wire [31:0] out;
wire done;
tcfp_coupling_unit #(.SOURCE_TANH(1)) mac(clk,edge_no==0,1'b1,
 north,south,east,west,32'd65536,32'd0,32'd0,32'd0,1'b1,out,done);
always @(posedge clk) begin
 if(edge_no<10) edge_no<=edge_no+1;
 if(edge_no==1) sampled<=north;
 if(edge_no>=2 && edge_no<=7) assert(!done && out==0);
 if(edge_no==8) begin
   assert(done && out==sampled);
   cover(done && sampled==32'h80000000);
 end
end
endmodule
