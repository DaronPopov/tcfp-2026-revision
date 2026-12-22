module probe;
 reg clk=0,b=1,r=1;wire tx,led; always #10 clk=!clk;
 h01 dut(clk,b,r,tx,led);
 integer n=0,v=0,x=0;
 always @(posedge clk) if(!dut.rst)begin
 if(dut.rx_valid)v=v+1;
 if(dut.array_start)$fatal;
 if(dut.tx_start)begin n=n+1;x=(x<<8)|dut.tx_data;end end
 task send(input [7:0] a);begin
 r=0;repeat(434)@(negedge clk);
 for(integer i=0;i<8;i++)begin r=a[i];repeat(434)@(negedge clk);end
 r=1;repeat(434)@(negedge clk);end endtask
 integer want,expectrx;
 initial begin
 if(!$value$plusargs("bytes=%d",want)||!$value$plusargs("rx=%d",expectrx))$fatal;
 if($test$plusargs("zero"))force dut.u_cmd.timer.epoch=0;
 repeat(8)@(negedge clk);b=0;repeat(6)@(negedge clk);dut.settle=262144;
 repeat(10080)@(negedge clk);
 send('h52);send('h1d);repeat(20000)@(negedge clk);
 $display("signature v=%d n=%d x=%h",v,n,x);
 if(v!=expectrx||n!=want||(n&&x!==32'h04010000))$fatal;
 n=0;send('h4d);repeat(20000)@(negedge clk);
 $display("M first bytes=%d head=%h",n,x);
 if((want==0 && n!=0)||(want!=0 && n<4))$fatal;
 $finish;end
endmodule
