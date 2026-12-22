// P03 replay slot and snapshot adapted from pinned P02 shell.
module p03_shell #(parameter integer N=2,parameter integer BINARY=0,localparam integer M=N*N)(
 input wire clk,rst,valid,take,init_req,query,
 input wire [1:0] mode,input wire [7:0] expected,
 input wire [M-1:0] sel,flags,input wire [32*M-1:0] values,
 output wire ready,output reg response,error,configured,
 output reg [7:0] epoch,output reg [32*M-1:0] phases,
 output reg [M-1:0] pending,move,notify,meta,
 output reg [7:0] ticks,output reg cleared
);
 reg full,launch,reset_q;
 reg [34*M+11:0] data;
 wire cr,done,err,conf,clear;
 wire [7:0] version,elapsed;
 wire [M-1:0] p,w,f,m;
 wire [32*M-1:0] x;
 assign ready=!full && !reset_q;
 wire put=valid && ready;
 wire ci,cq;
 wire [1:0] cm;
 wire [7:0] ce;
 wire [M-1:0] cs,cg;
 wire [32*M-1:0] cv;
 assign {ci,cq,cm,ce,cs,cg,cv}=data;
`ifdef B1
 p01_core #(.N(N)) engine(
`else
 p03_core #(.N(N),.LIVE(BINARY)) engine(
`endif
 clk,reset_q,launch,1'b1,ci,cq,cm,ce,cs,cg,cv,cr,done,err,conf,version,x,p,w,f,m,elapsed,clear);
 always @(posedge clk) begin
   reset_q<=rst;
   if(rst || reset_q) begin
     full<=0;launch<=0;response<=0;error<=0;configured<=0;cleared<=0;
     epoch<=0;ticks<=0;phases<=0;data<=0;
     pending<=0;move<=0;notify<=0;meta<=0;
   end else begin
     pending<=p;move<=w;notify<=f;meta<=m;
     launch<=put;
     if(put) begin
       full<=1;data<={init_req,query,mode,expected,sel,flags,values};
     end
     if(done) begin
       phases<=x;epoch<=version;response<=1;error<=err;
       configured<=conf;ticks<=elapsed+8'd2;cleared<=clear;
     end else if(response && take) begin response<=0;full<=0;end
   end
 end
endmodule
