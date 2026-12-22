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
 p01_core dut(.*);
`else
 p01_core #(.N(N)) dut(.*);
`endif
 task tick;begin #10 clk=1;#10 clk=0;#1;end endtask
 integer f,t,h,r,i,count=0,md,pub,peak;
 reg [1023:0] path;
 task reject;begin
   save=phases;valid=1;tick;
   if(!response || !error || phases!==save)$fatal;
   valid=0;take=1;tick;take=0;
 end endtask
 initial begin
   #150;tick;rst=0;
   reject;
   if(!$value$plusargs("data=%s",path))$fatal;
   f=$fopen(path,"r");
   while($fscanf(f,"%d %d %h %h %h %d %h %d",mode,t,sel,flags,values,h,y,r)==8)begin
     init_req=t==0;valid=1;expected=t-1;#1;
     if(!ready)$fatal;
     md=$countones(meta);pub=0;peak=0;
     tick;
     if(ready || response || error || cleared!==r[0])$fatal;
     for(i=0;i<h;i=i+1)begin
       if($fscanf(f,"%h %h %h",ep,ew,z)!=3)$fatal;
       if(response || pending!==ep || move!==ew)$fatal(1,"race %d %d pending=%h exp=%h move=%h exp=%h phases=%h",count,i,pending,ep,move,ew,phases);
       md=md+$countones(meta);pub=pub+$countones(notify)*(mode==1?1:2);
       if(peak<$countones(pending))peak=$countones(pending);
       tick;if(phases!==z)$fatal(1,"state %d %d",count,i);
     end
     if(response || pending!==0 || move!==0)$fatal;
     tick;
     if(!response || error || !configured || epoch!==t[7:0] || phases!==y || ticks!==h+2)$fatal;
     valid=0;
     repeat(count%3)begin tick;if(!response || ready || phases!==y || move!==0)$fatal;end
     $display("P %0d %0d %0d %0d %0d %0d",count,md,pub,peak,ticks,count%3);
     take=1;tick;take=0;count=count+1;
   end
   if(count!=999)$fatal;
   init_req=0;expected=epoch+1;reject;
   expected=epoch;query=1;valid=1;tick;if(error || !response || phases!==y)$fatal;
   query=0;take=1;valid=0;tick;take=0;
   mode=3;reject;
   mode=0;init_req=1;valid=1;tick;tick;take=1;tick;take=0;
   init_req=0;expected=0;sel=1;flags=1;values=3;reject;
   values=32'h7fffffff;valid=1;tick;if(!pending[0])$fatal;
   rst=1;tick;if(configured || response || |pending || |phases)$fatal;
   rst=0;init_req=1;tick;tick;if(!response || error)$fatal;
   $display("PASS");$finish;
 end
endmodule
