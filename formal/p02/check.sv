// Free source vectors sampled on each accepted edge. Two-cycle sink stall.
module proof(input clk,input [3:0] a,b);
 reg [5:0] t=0;
 reg [3:0] src;
 wire ready,response,error,configured,cleared;
 wire [7:0] epoch,ticks;
 wire [3:0] pending,move,notify,meta;
 wire [127:0] phases;
 wire [3:0] s=t==7?a:b;
 wire [127:0] v;
 for(genvar i=0;i<4;i++) assign v[32*i+:32]={1'b0,{31{s[i]}}};
 p02_shell dut(clk,t==0,t==2 || t==7 || t==23,t==6 || t==22 || t==36,
    t==2,1'b0,2'd1,t==23?8'd1:8'd0,4'hf,4'hf,v,
    ready,response,error,configured,epoch,phases,pending,move,notify,meta,ticks,cleared);
 always @(posedge clk) begin
   t<=t+1;
   if(t==7 || t==23)src<=s;
 end
 always @* begin
   if(t==2 || t==7 || t==23 || t==37) assert(ready);
   if(t==6)assert(response && configured && !error);
   if((t>=8 && t<=22)||(t>=24 && t<=36))begin
     assert(!ready);
     if(t==20 || t==21 || t==22 || t==36)assert(response);
     if(response)begin
       assert(configured && !error && pending==0);
       assert(epoch==(t<23?1:2));
       for(integer j=0;j<4;j=j+1)
         assert(phases[32*j+:32]==((src[j]|src[(j+2)%4])?32'h7fffffff:0));
     end
   end
 end
endmodule
