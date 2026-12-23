// Side two only. Stable session selector and every signed sample byte symbolic.
module proof(input clk,choose,input [31:0] samples);
 reg [5:0] t=0;
 reg ring;
 wire [3:0] b;
 for(genvar i=0;i<4;i++)assign b[i]=!samples[8*i+7] && samples[8*i+:7]>=7'd10;
 reg [3:0] src,prior;
 wire [1:0] cols=src[1:0]|src[3:2];
 wire [3:0] ranked=src | {1'b0,{2{src[0]|src[3]}},1'b0};
`ifdef NATIVE
 wire [3:0] cyclic={4{|src}};
`else
 wire [3:0] cyclic={cols,cols};
`endif
 wire [3:0] goal=ring?cyclic:ranked;
 wire rst=t==0 || t==30;
 wire valid=t==2 || t==7 || t==18 || t==29 || t==32;
 wire take=t==6 || t==17 || t==28;
 wire ready,response,error,configured,cleared;
 wire [7:0] epoch,ticks;
 wire [3:0] pending,move,notify,meta,delta,exposed;
 wire [1:0] trip;
 g01_live dut(clk,rst,valid,take,t==2 || t==32,ring,t==18?8'd1:t==29?8'd2:8'd0,
   samples,ready,response,error,configured,cleared,epoch,ticks,exposed,trip,pending,move,notify,meta,delta);
 always @(posedge clk) begin
   t<=t+1;
   if(!t)ring<=choose;
   if(t==2)src<=0;
   if(t==7 || t==18)begin prior<=src;src<=b;end
 end
 always @* begin
   if(valid)assert(ready);
   if(t==6 || t==36)assert(response && configured && !error && !exposed && !trip && !epoch);
   if(t==31)assert(!ready && !response && !configured);
   if((t>=8 && t<=17)||(t>=19 && t<=28))begin
     assert(!ready);
     assert(delta==(src^prior));
     if(t==8 || t==19)assert(!response);
     if(t==16 || t==17 || t==27 || t==28)assert(response);
     if(response)begin
       assert(!error && configured && !pending && !move);
       assert(epoch==(t<18?1:2));
       assert(exposed==goal && trip==(goal[1:0]&goal[3:2]));
       assert(cleared==(ring && |(prior & ~src)));
     end
   end
 end
endmodule
