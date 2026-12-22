`timescale 1ns/1ps
module race;
 reg clk=0,rst=1,valid=0,take=0,init_req=0,ring=1;
 reg [7:0] expected=0;
 reg [31:0] samples=0;
 wire ready,response,error,configured,cleared;
 wire [7:0] epoch,ticks;
 wire [3:0] exposed,pending,move,notify,meta,delta;
 wire [1:0] trip;
 p03_live dut(.*);
 task tick;begin #10 clk=1;#10 clk=0;end endtask
 task reset;begin
   rst=1;tick;if(response || ready || configured)$fatal(1,"reset");
   rst=0;tick;if(!ready || response)$fatal(1,"release");
 end endtask
 task read(input [3:0] x,input [7:0] id);begin
   while(!response)begin if(ready)$fatal(1,"busy");tick;end
   if(error || exposed!==x || epoch!==id)$fatal(1,"snapshot");
   take=1;tick;take=0;if(!ready)$fatal(1,"take");
 end endtask
 task start;begin init_req=1;valid=1;tick;valid=0;init_req=0;read(0,0);end endtask
 integer j;
 initial begin #200000;$fatal(1,"deadline");end
 initial begin
   reset;start;
   valid=1;samples=10;tick;
   samples=0;expected=1;
   while(!response)begin if(ready)$fatal(1,"duplicate");tick;end
   repeat(50)begin if(ready || !response || exposed!==5 || epoch!==1)$fatal(1,"held");tick;end
   read(5,1);tick;valid=0;read(0,2);
   expected=2;samples=10;valid=1;tick;tick;tick;valid=0;reset;
   expected=3;valid=1;tick;valid=0;tick;tick;
   if(!response || !error || configured)$fatal(1,"stale");
   reset;start;
   for(j=0;j<513;j=j+1)begin
     expected=j;valid=1;samples=j%2?0:10;tick;valid=0;
     read(j%2?0:5,j+1);
   end
   $display("PASS reset, pending input across 50 stalls, two wraps");$finish;
 end
endmodule
