// Symbolic successive arbitrary ring source vectors. Idle drain between epochs.
module proof(input clk,input [3:0] a,b);
 reg [4:0] t=0;
 reg [3:0] src;
 wire ready,response,error,configured,cleared;
 wire [7:0] epoch,ticks;
 wire [3:0] pending,move,notify,meta;
 wire [127:0] phases;
 wire [3:0] s=t==4?a:b;
 wire [127:0] v;
 for(genvar i=0;i<4;i++) assign v[32*i+:32]={1'b0,{31{s[i]}}};
 p01_core dut(clk,t==0,t==1 || t==4 || t==11,1'b1,t==1,1'b0,2'd1,
   t==11?8'd1:8'd0,4'hf,4'hf,v,ready,response,error,configured,epoch,phases,pending,move,notify,meta,ticks,cleared);
 always @(posedge clk) begin
   t<=t+1;
   if(t==4 || t==11)src<=s;
 end
 always @* begin
   if(t==4 || t==11) assert(ready);
   if(t==10 || t==17)begin
     assert(configured && !error && ready && pending==0);
     assert(epoch==(t==10?1:2));
     for(integer j=0;j<4;j=j+1)
       assert(phases[32*j+:32]==((src[j]|src[(j+2)%4])?32'h7fffffff:0));
   end
 end
endmodule
