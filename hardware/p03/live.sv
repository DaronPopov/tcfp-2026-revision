// P03 stream v1. All transfers are rising-edge. One reserved response slot.
module p03_live #(parameter integer N=2, localparam integer M=N*N)(
 input wire clk,rst,valid,take,init_req,ring,
 input wire [7:0] expected,
 input wire [8*M-1:0] samples,
 output wire ready, output reg response,error,configured,cleared,
 output reg [7:0] epoch,ticks,
 output reg [M-1:0] exposed, output reg [N-1:0] trip,
 output reg [M-1:0] pending,move,notify,meta,delta);
 reg occupied,release_q,launch,start,cyclic;
 reg [7:0] tag;
 reg [M-1:0] previous,frame;
 assign ready=!occupied && !release_q;
 wire put=ready && valid;
 wire done,err,conf,clear,available;
 wire [7:0] id,elapsed;
 wire [M-1:0] p,w,f,m,gates,alarm,active;
 wire [32*M-1:0] words,x;
 wire [N-1:0] columns;
 for(genvar i=0;i<M;i++) begin:source
   assign active[i]=$signed(samples[8*i+:8])>=8'sd10;
   assign gates[i]=cyclic || ((i/N+i%N)%N<N-1);
   assign words[32*i+:32]={1'b0,{31{frame[i]}}};
   assign alarm[i]=x[32*i];
 end
 for(genvar j=0;j<N;j++) begin:sink
   wire [N-1:0] column;
   for(genvar k=0;k<N;k++)assign column[k]=alarm[k*N+j];
   assign columns[j]=&column;
 end
`ifdef OLD1
 p01_core #(.N(N)) engine(
`elsif OLD2
 p02_core #(.N(N)) engine(
`else
 p03_core #(.N(N),.LIVE(1)) engine(
`endif
   clk,release_q,launch,1'b1,start,1'b0,{1'b0,cyclic},tag,delta,gates,words,
   available,done,err,conf,id,x,p,w,f,m,elapsed,clear);
 always @(posedge clk) begin
   release_q<=rst;
   if(rst || release_q) begin
     occupied<=0;launch<=0;response<=0;error<=0;configured<=0;
     previous<=0;epoch<=0;ticks<=0;cleared<=0;exposed<=0;trip<=0;
     pending<=0;move<=0;notify<=0;meta<=0;delta<=0;
   end else begin
     launch<=put;
     pending<=p;move<=w;notify<=f;meta<=m;
     if(put)begin
       occupied<=1;frame<=active;delta<=init_req?0:active^previous;
       cyclic<=ring;start<=init_req;tag<=expected;
     end
     if(done)begin
       response<=1;error<=err;configured<=conf;epoch<=id;
       ticks<=elapsed+8'd2;cleared<=clear;
       if(!err)begin
         exposed<=alarm;trip<=columns;previous<=start?0:frame;
       end
     end else if(response && take)begin response<=0;occupied<=0;end
   end
 end
endmodule
