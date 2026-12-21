module tb;
bit clk;
reg rst,start,full;
integer n,s,e,w,a,b,c,d,i,fd;
wire signed [31:0] out;
wire done;
tcfp_coupling_unit #(.SOURCE_TANH(1)) dut(clk,rst,start,n,s,e,w,a,b,c,d,full,out,done);
initial begin
 fd=$fopen("inputs","r");
 while ($fscanf(fd,"%d %d %d %d %d %d %d %d %d %d %d %d",i,rst,start,full,n,s,e,w,a,b,c,d)==12) begin
  #2 clk=1; #1;
  $display("%0d %0d %0d",i,out,done);
  #1 clk=0;
 end
 $finish;
end
endmodule
