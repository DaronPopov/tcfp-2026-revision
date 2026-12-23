`timescale 1ns/1ps
module cancel;
 reg clk=0,rst=1,valid=0,take=0,init_req=1,ring=1;
 reg [7:0] expected=0;
 reg [31:0] samples=0;
 wire ready,response,error,configured,cleared;
 wire [7:0] epoch,ticks;
 wire [3:0] exposed,pending,move,notify,meta,delta;
 wire [1:0] trip;
 g01_live dut(.*);
 task tick;begin #2 clk=1;#2 clk=0;end endtask
 initial begin
   tick;tick;rst=0;tick;
   valid=1;tick;valid=0;repeat(4)tick;
   if(!response || !configured || error)$fatal(1,"missing reply");
   rst=1;tick;
   if(response || ready || configured)$fatal(1,"stale reply on reset");
   tick;rst=0;tick;
   if(response || !ready || configured)$fatal(1,"release");
   $display("PASS cancel");$finish;
 end
endmodule
