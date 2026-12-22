module starttest;
 reg clk=0,button=1,rx=1,valid=0;
 wire tx,led;
 h01 dut(clk,button,rx,tx,led);
 always #5 clk=!clk;
 integer bytesout=0,epoch=0;
 always @(posedge clk) if(!dut.rst)begin
  if(!dut.admitted && (dut.u_cmd.proto_state!==0 || dut.array_start || dut.tx_start))$fatal;
  if(dut.tx_start)bytesout=bytesout+1;
 end
 task tick;begin @(negedge clk);end endtask
 task check_start;begin
  wait(!dut.rst); tick;
  valid=1;repeat(5)tick;valid=0;
  repeat(10034)tick;
  if(dut.admitted!==0)$fatal;
  tick;epoch=epoch+1;
  if(dut.admitted!==1||dut.u_cmd.timer.snap[1]!==epoch||dut.u_cmd.timer.snap[3]!==8)$fatal;
  valid=1;tick;valid=0;repeat(15)tick;
  if(!dut.tx_start && bytesout==0)$fatal;
  $display("admitted after calibration epoch %d bytes started %d",epoch,bytesout);
 end endtask
 initial begin
  force dut.rx_valid=valid;force dut.rx_data=8'h4d;force dut.tx_busy=0;
  repeat(9)tick;#2 button=0;check_start;
  button=1;repeat(7)tick;if(!dut.rst||dut.u_cmd.timer.snap[3]!==0)$fatal;
  bytesout=0;#7 button=0;check_start;
  repeat(300)tick;if(bytesout!=96)$fatal;
  $display("PASS early byte suppression, reset during M, 96-byte recovery");$finish;
 end
 initial #7000000 $fatal;
endmodule
