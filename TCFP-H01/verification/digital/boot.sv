`timescale 1ns/1ps
module boot;
 reg clk=0,button=1,rx=1;
 wire tx,led;
 h01 dut(.refclk(clk),.uart_rxd(rx),.btnC(button),.led(led),.uart_txd(tx));
 always #5 clk=~clk;
 task put(input [7:0] b);
 begin
  rx=0;#8680;
  for(integer i=0;i<8;i++)begin rx=b[i];#8680;end
  rx=1;#8680;
 end
 endtask
 initial begin
  #50000;button=0;#5400000;
  if(tx!==1||led!==0)$fatal;
  $display("IDLE PASS");
  put(8'h52);put(8'h1d);
 end
 reg [31:0] outb=0;
 initial begin
  #5450000;
  for(integer j=0;j<4;j++) begin
   @(negedge tx);#4340;if(tx!==0)$fatal;
   for(integer i=0;i<8;i++) begin #8680;outb[24-8*j+i]=tx;end
   #8680;if(tx!==1)$fatal;
  end
  $display("READ %h",outb);
  if(outb!==32'h04010000)$fatal;
  $display("BOOT PASS");$finish;
 end
 initial #6500000 $fatal;
endmodule
