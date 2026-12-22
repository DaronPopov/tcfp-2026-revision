// Independent postcondition for a two-row ring. All 32 raw sample bits arbitrary.
module proof(input clk,input [31:0] samples);
 reg [5:0] t=0;
 wire [3:0] b;
 for(genvar i=0;i<4;i++)assign b[i]=!samples[8*i+7] && samples[8*i+:7]>=7'd10;
 reg [3:0] src,prior;
 wire [1:0] cols=src[1:0]|src[3:2];
 wire rst=t==0 || t==26;
 wire valid=t==2 || t==7 || t==16 || t==25 || t==28;
 wire take=t==6 || t==15 || t==24;
 wire ready,response,error,configured,cleared;
 wire [7:0] epoch,ticks;
 wire [3:0] pending,move,notify,meta,delta,exposed;
 wire [1:0] trip;
 p03_live dut(clk,rst,valid,take,t==2 || t==28,1'b1,t==16?8'd1:t==25?8'd2:8'd0,
   samples,ready,response,error,configured,cleared,epoch,ticks,exposed,trip,pending,move,notify,meta,delta);
 always @(posedge clk) begin
   t<=t+1;
   if(t==2)src<=0;
   if(t==7 || t==16)begin prior<=src;src<=b;end
 end
 always @* begin
   if(valid)assert(ready);
   if(t==6 || t==32)assert(response && configured && !error && !exposed && !trip && !epoch);
   if(t==27)assert(!ready && !response && !configured);
   if((t>=8 && t<=15)||(t>=17 && t<=24))begin
     assert(!ready);
     assert(delta==(src^prior));
     if(t==8 || t==17)assert(!response);
     if(t==14 || t==15 || t==23 || t==24)assert(response);
     if(response)begin
       assert(!error && configured && !pending && !move);
       assert(epoch==(t<16?1:2));
       assert(exposed=={cols,cols} && trip==cols);
       assert(cleared==(|(prior & ~src)));
     end
   end
 end
endmodule
