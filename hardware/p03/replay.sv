`timescale 1ns/1ps
module tb;
 parameter N=2;
 localparam M=N*N;
 reg clk=0,rst=1,valid=0,take=0,init_req=0,query=0;
 reg [1:0] mode=0; reg [7:0] expected=0;
 reg [M-1:0] sel=0,flags=0,ep,ew;
 reg [32*M-1:0] values=0,y,z,save;
 wire ready,response,error,configured,cleared;
 wire [7:0] epoch,ticks;
 wire [M-1:0] pending,move,notify,meta;
 wire [32*M-1:0] phases;
`ifdef NET
 p03_shell dut(.*);
`else
 p03_shell #(.N(N)) dut(.*);
`endif
 task tick; begin #(N==2 ? 10.0 : 5.883) clk=1; #(N==2 ? 10.0 : 5.882) clk=0; end endtask
 integer f,t,h,r,i,count=0,md,pub,peak,stalls;
 reg [1023:0] path;
 task reject;begin
   save=phases;valid=1;tick;valid=0;tick;tick;
   if(!response || !error || phases!==save)$fatal(1,"reject");
   take=1;tick;take=0;
 end endtask
 task work;begin
   tick;
   if(response!==0 || ready!==0)$fatal(1,"early %d",count);
   md=md+$countones(meta);pub=pub+$countones(notify)*(mode==1?1:2);
   if(peak<$countones(pending))peak=$countones(pending);
 end endtask
 initial begin
   #150;tick;tick;rst=0;tick;
   reject;
   if(!$value$plusargs("data=%s",path))$fatal;
   f=$fopen(path,"r");
   while($fscanf(f,"%d %d %h %h %h %d %h %d",mode,t,sel,flags,values,h,y,r)==8)begin
     init_req=t==0;valid=1;expected=t-1;
     if(ready!==1)$fatal;
     tick;valid=0;md=0;pub=0;peak=0;
     work;
`ifdef FIXED
     for(i=0;i<h;i=i+1)if($fscanf(f,"%h %h %h",ep,ew,z)!=3)$fatal;
     repeat(N)work;
`else
     for(i=0;i<h;i=i+1)begin
       if($fscanf(f,"%h %h %h",ep,ew,z)!=3)$fatal;
       work;
       if(pending!==ep)$fatal(1,"launch %d %d",count,i);
`ifndef B1
       if(mode==2)begin
       if(move!==0)$fatal;
       work;if(pending!==0 || move!==0)$fatal;
       work;if(pending!==0)$fatal;end
`endif
       if(move!==ew)$fatal(1,"commit %d %d",count,i);
     end
     work;
     if(pending!==0 || move!==0)$fatal;
`endif
     tick;
     if(response!==1 || error!==0 || configured!==1 || epoch!==t[7:0] || phases!==y || cleared!==r[0])$fatal(1,"answer %d",count);
`ifdef B1
     if(ticks!==h+4)$fatal;
`elsif FIXED
     if(ticks!==N+3)$fatal;
`else
     if(ticks!==(mode==2?3:1)*h+4)$fatal;
`endif
     stalls=count%37==0?31:(count*17)%5;
     repeat(stalls)begin tick;if(!response || ready || phases!==y || epoch!==t[7:0] || error)$fatal;end
     $display("P %0d %0d %0d %0d %0d %0d",count,md,pub,peak,ticks,stalls);
     take=1;tick;take=0;count=count+1;
   end
   if(count!=999)$fatal;
   init_req=0;expected=epoch+1;reject;
   expected=epoch;query=1;valid=1;tick;valid=0;tick;tick;if(error || !response || phases!==y)$fatal;
   query=0;take=1;tick;take=0;
   mode=3;reject;
   mode=0;init_req=1;valid=1;tick;valid=0;repeat(3)tick;
`ifdef FIXED
   repeat(N-1)tick;
`endif
   take=1;tick;take=0;
   init_req=0;expected=0;sel=1;flags=1;values=3;reject;
   values=32'h7fffffff;valid=1;tick;valid=0;tick;tick;if(!pending[0])$fatal;
   rst=1;tick;if(configured || response || |pending || |phases)$fatal;
   rst=0;tick;valid=1;init_req=1;tick;valid=0;repeat(3)tick;
`ifdef FIXED
   repeat(N-1)tick;
`endif
   if(!response || error)$fatal;
   $display("PASS");$finish;
 end
endmodule
