`timescale 1ns/1ps
module tb;
 parameter N=2;
 localparam M=N*N;
 reg clk=0,rst=1,valid=0,take=0,init_req=0,ring=0;
 reg [7:0] expected=0;
 reg [8*M-1:0] samples=0;
 wire ready,response,error,configured,cleared;
 wire [7:0] epoch,ticks;
 wire [M-1:0] exposed,pending,move,notify,meta,delta;
 wire [N-1:0] trip;
`ifdef NET
 p03_live dut(.*);
`else
 p03_live #(.N(N)) dut(.*);
`endif
 task tick; begin #(N==2?10.0:5.883) clk=1;#(N==2?10.0:5.882) clk=0;end endtask
 integer f,t,h,r,s,g,i,j,k,nrow=0,cycles,e,w,md,pub,peak,limit=100000,held;
 reg [1023:0] file;
 reg [M-1:0] y,sel,ep,ew,old;
 reg [N-1:0] want;
 task reset;begin rst=1;tick;tick;rst=0;tick;if(!ready || configured || response)$fatal(1,"reset");end endtask
 initial begin
   #150;reset;
   valid=1;tick;valid=0;tick;tick;if(!error || !response)$fatal(1,"startup");
   reset;
   init_req=1;valid=1;tick;valid=0;tick;reset;
   if(!$value$plusargs("data=%s",file))$fatal;
   if(!$value$plusargs("limit=%d",limit))limit=100000;
   f=$fopen(file,"r");
   while(nrow<limit && $fscanf(f,"%d %d %h %h %d %d %h",ring,t,samples,y,h,r,sel)==7)begin
     init_req=t==0;expected=t-1;valid=1;
     if(ready!==1)$fatal(1,"ready");
     tick;valid=0;cycles=1;e=0;w=0;md=0;pub=0;peak=0;
     if(delta!==sel)$fatal(1,"producer %d",nrow);
     i=0;
     while(!response && cycles<50)begin
       if(ready!==0)$fatal(1,"double");
       tick;cycles=cycles+1;
       md=md+$countones(meta);e=e+$countones(pending);w=w+$countones(move);
       pub=pub+$countones(notify)*(ring?1:2);
       if($countones(pending)>peak)peak=$countones(pending);
`ifndef FIX
       if(|pending)begin
         if(i>=h || $fscanf(f,"%h %h %d",ep,ew,g)!=3)$fatal(1,"extra");
         i=i+1;
         if(pending!==ep)$fatal(1,"work %d",nrow);
`ifndef OLD2
         if(move!==ew || $countones(notify)*(ring?1:2)!=g)$fatal(1,"commit %d",nrow);
`endif
       end
`endif
     end
`ifdef FIX
     repeat(h)if($fscanf(f,"%h %h %d",ep,ew,g)!=3)$fatal;
`else
     if(i!=h)$fatal(1,"lost");
`endif
     want='1;
     for(j=0;j<M;j=j+1)want[j%N]=want[j%N]&y[j];
     if(response!==1 || error!==0 || configured!==1 || epoch!==t[7:0] ||
        ticks!==cycles || cleared!==r[0] || exposed!==y || trip!==want)
        $fatal(1,"answer %d %h %h %d",nrow,exposed,y,cycles);
     held=(nrow%37==0)?19:(nrow*13)%4;
     repeat(held)begin tick;if(!response || ready || exposed!==y || trip!==want || epoch!==t[7:0])$fatal(1,"stall");end
     $display("T %0d %0d %0d %0d %0d %0d %0d %0d",nrow,cycles,e,w,md,pub,peak,held);
     take=1;tick;take=0;nrow=nrow+1;
   end
   if(nrow!=1452 && nrow!=limit)$fatal;
   old=exposed;expected=epoch+1;init_req=0;valid=1;tick;valid=0;tick;tick;
   if(!response || !error || exposed!==old)$fatal(1,"reject");
   reset;
   $display("PASS");$finish;
 end
endmodule
