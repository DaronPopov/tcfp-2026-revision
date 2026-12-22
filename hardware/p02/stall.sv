`timescale 1ns/1ps
module stall;
 reg clk=0,rst=1,valid=0,take=0,init_req=0,query=0;
 reg [1:0] mode=1;
 reg [7:0] expected=0;
 reg [3:0] sel=0,flags=15;
 reg [127:0] values=0;
 wire ready,response,error,configured,cleared;
 wire [7:0] epoch,ticks;
 wire [3:0] pending,move,notify,meta;
 wire [127:0] phases;
 p02_shell dut(.*);
 task tick;begin #5 clk=1; #5 clk=0;end endtask
 task finish_ok;begin
   while(!response) tick;
   if(error || ready || !configured)$fatal;
   take=1;tick;take=0;
 end endtask
 initial begin #40000;$fatal(1,"watchdog");end
 initial begin
   tick;tick;rst=0;tick;valid=1;init_req=1;tick;valid=0;finish_ok;
   init_req=0;valid=1;sel=1;values=32'h7fffffff;tick;
   // Next request already offered during previous propagation.
   values=0;expected=1;
   while(!response)begin if(ready)$fatal;tick;end
   repeat(55)begin
     if(ready || epoch!==1 || !response || phases!==128'h000000007fffffff000000007fffffff)$fatal;
     tick;
   end
   take=1;tick;take=0;
   if(!ready)$fatal;
   tick;valid=0;finish_ok;
   if(epoch!==2 || !cleared || phases!==0)$fatal;
   for(integer j=0;j<512;j=j+1)begin
     expected=epoch;valid=1;tick;valid=0;finish_ok;
     if(ticks!==4 || epoch!==((j+3)%256) || phases!==0)$fatal;
   end
   $display("PASS held deletion, 55 stalls, 512 no-ops and two wraps");$finish;
 end
endmodule
