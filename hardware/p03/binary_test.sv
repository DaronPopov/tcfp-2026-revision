`timescale 1ns/1ps
module tb;
 parameter N=7;
 localparam M=N*N;
 reg clk=0,rst=1,valid=0,take=0,init_req=0,query=0,ring=0;
 reg [7:0] expected;
 reg [M-1:0] sel,flags,active;
 wire ready,response,error,configured,cleared;
 wire [7:0] epoch,ticks;
 wire [M-1:0] pending,move,notify,meta,result;
 reg [32*M-1:0] values,y,z;reg [M-1:0] ep,ew,goal;
 integer f,mode,t,h,r,j,i,count=0;
 reg [1023:0] file;
`ifdef NET
 p03_binary dut(.*);
`else
 p03_binary #(.N(N)) dut(.*);
`endif
 task tick;begin #5.883 clk=1;#5.882 clk=0;end endtask
 initial begin
   #150;tick;tick;rst=0;tick;
   if(!$value$plusargs("data=%s",file))$fatal;
   f=$fopen(file,"r");
   while($fscanf(f,"%d %d %h %h %h %d %h %d",mode,t,sel,flags,values,h,y,r)==8)begin
     if(mode!=2)begin
       for(j=0;j<M;j=j+1)begin
         active[j]=values[32*j];goal[j]=y[32*j];
         if(values[32*j+:32]!=={1'b0,{31{active[j]}}} || y[32*j+:32]!=={1'b0,{31{goal[j]}}})$fatal;
       end
       if(ready!==1)$fatal;
       valid=1;expected=t-1;init_req=t==0;ring=mode==1;
       tick;valid=0;tick;
     end
     repeat(h)begin
       if($fscanf(f,"%h %h %h",ep,ew,z)!=3)$fatal;
       if(mode!=2)begin tick;if(move!==ew || pending!==ep || response!==0)$fatal;end
     end
     if(mode!=2)begin
       tick;if(response!==0)$fatal;
       tick;
       if(response!==1 || error!==0 || epoch!==t[7:0] || cleared!==r[0] || ticks!==h+4 || result!==goal)$fatal;
       repeat(count%3)begin tick;if(!response || ready || result!==goal)$fatal;end
       take=1;tick;take=0;count=count+1;
     end
   end
   if(count!=666)$fatal;
   $display("PASS");$finish;
 end
endmodule
