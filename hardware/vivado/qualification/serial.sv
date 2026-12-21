`timescale 1ps/1ps
module serial06;
bit clk=0,btn=1,rx=1;
wire tx;
wire [15:0] led;
tcfp_a200t_top dut(.clk(clk),.btnC(btn),.uart_rxd(rx),.uart_txd(tx),.led(led));
always begin #5882 clk=1; #5883 clk=0;end
`ifdef NER_RX_SMOKE
// Tap only named nets in the generated design. Never force a net.
integer accepted=0;
always @(negedge clk) begin
 if(!btn && dut.rst===1'b0) begin
   if(dut.rx_error!==1'b0 || dut.rx_valid===1'bx) $fatal(1,"unknown or erroneous RX");
   if(dut.rx_valid===1'b1) begin
     if(dut.rx_data!==(accepted==0 ? 8'h42 : 8'h07)) $fatal(1,"unexpected RX byte");
     $display("RX %0d %02h at %0t",accepted,dut.rx_data,$time);
     accepted=accepted+1;
   end
 end
end
`endif
integer f,g,i,j,l,b,q,received=0;
reg [7:0] r;
task drive(input bit v);
begin rx=v; repeat(109) @(negedge clk); end
endtask
initial begin
 f=$fopen("stim","r");
 if($fscanf(f,"%d %d %d %d",i,j,l,b)!=4)$fatal;
 repeat(30) @(negedge clk);btn=0;repeat(20) @(negedge clk);
 for(i=0;i<5;i=i+1) begin
  if($fscanf(f,"%d",l)!=1)$fatal;
  for(j=0;j<l;j=j+1)begin
   if($fscanf(f,"%d",b)!=1)$fatal;
   drive(0);
   for(q=0;q<8;q=q+1)drive(b[q]);
   drive(1);
   repeat(20)@(negedge clk);
`ifdef NER_RX_SMOKE
   if(i==0 && j==1) begin
     if(accepted!=2 || led!==16'b0 || tx!==1'b1 || received!=0) $fatal(1,"unexpected startup state");
     $display("RX SMOKE PASS 2 at %0t",$time);
     $finish;
   end
`endif
  end
  $display("sent %0d at %0t",i,$time);
  repeat(7000)@(negedge clk);
 end
 repeat(880000)@(negedge clk);
 if(received!=792)$fatal;
 $display("SERIAL PASS %0d",received);
 $finish;
end
integer k,exp;
initial begin
 g=$fopen("reply","r");
 wait(!btn);
 forever begin
  @(negedge tx);repeat(163)@(posedge clk);
  for(k=0;k<8;k=k+1)begin r[k]=tx; repeat(109)@(posedge clk);end
  if($fscanf(g,"%h",exp)!=1 || r!==exp[7:0] || tx!==1'b1)begin
   $display("byte %d expected %h got %h stop %b",received,exp,r,tx);$fatal;
  end
  received=received+1;
 end
end
endmodule
