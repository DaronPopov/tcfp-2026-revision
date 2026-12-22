module test #(parameter N=2);
 reg clk=0,button=1,rx=1;
 wire tx,led;
 always #5 clk=!clk;
 h01 #(.SIDE(N)) dut(clk,button,rx,tx,led);
 integer trace,edgecount=0;
 reg last_run=0;
 initial trace=$fopen("trace","w");
 always @(posedge clk) begin
  if(dut.rst) edgecount=0;
  else begin
   if(dut.u_cmd.prog_busy!=last_run) $fdisplay(trace,"%s %0d",dut.u_cmd.prog_busy?"B":"F",edgecount);
   last_run=dut.u_cmd.prog_busy;
   if(dut.array_start)$fdisplay(trace,"I %0d",edgecount);
   if(dut.u_array.step_start)$fdisplay(trace,"S %0d",edgecount);
   if(|dut.u_array.pulses)$fdisplay(trace,"P %0d %h",edgecount,dut.u_array.pulses);
   if(dut.array_done)$fdisplay(trace,"D %0d",edgecount);
   edgecount=edgecount+1;
  end
 end
 always @(negedge clk) if(!dut.rst && !dut.u_cmd.prog_busy && last_run) begin
  @(negedge clk);
  $fwrite(trace,"M ");
  for(integer m=0;m<18;m=m+1)$fwrite(trace,"%08h",dut.u_cmd.timer.snap[m]);
  for(integer m=0;m<6;m=m+1)$fwrite(trace,"%08h",{18'b0,dut.u_cmd.timer.cal[m]});
  $fdisplay(trace,"");
 end
 integer count=0,id=-1,f,j,i,n,len,b,sz,k,t=0;
 reg valid=0;
 reg [7:0] data;
 task tick; begin @(negedge clk);end endtask
 always @(negedge clk) begin
  t=t+1;
  if(!dut.rst)begin
   if(^{dut.array_start,dut.array_done,dut.tx_start,dut.array_busy}===1'bx)$fatal(1,"unknown control");
   if(dut.array_start)$display("I %0d",t);
   if(|dut.u_array.pulses)$display("P %0d %h",t,dut.u_array.pulses);
   if(dut.array_done)begin
    $write("D %0d",t);
    for(k=0;k<N*N;k=k+1)$write(" %032h",dut.u_array.tile_state_out[k]);
    $display("");
   end
  end
 end
`ifdef SERIAL
 initial forever begin
  @(negedge tx);
  if(!dut.rst)begin
   repeat(217)tick;
   if(tx!==0)$fatal;
   for(integer q=0;q<8;q=q+1)begin repeat(434)tick;data[q]=tx;end
   repeat(434)tick;if(tx!==1)$fatal;
   $display("T %02h",data);count=count+1;
  end
 end
`else
 always @(negedge clk) if(!dut.rst && dut.tx_start)begin $display("T %02h",dut.tx_data);count=count+1;end
`endif
 initial begin
  f=$fopen("stim","r");
`ifndef SERIAL
  force dut.rx_data=data; force dut.rx_valid=valid; force dut.tx_busy=0;
`endif
  repeat(8)tick;button=0;
  wait(!dut.rst);repeat(10080)tick;
  while($fscanf(f,"%d",id)==1)begin
   $display("B %0d",id);
   for(j=0;j<6;j=j+1)begin
    if($fscanf(f,"%d %d",len,sz)!=2)$fatal;
    sz=sz+count;
    for(i=0;i<len;i=i+1)begin
     if($fscanf(f,"%d",b)!=1)$fatal;
`ifdef SERIAL
     rx=0;repeat(434)tick;
     for(integer h=0;h<8;h=h+1)begin rx=b[h];repeat(434)tick;end
     rx=1;repeat(434)tick;
`else
     data=b;valid=1;tick;valid=0;repeat(3)tick;
`endif
    end
    wait(count>=sz);
`ifdef SERIAL
    repeat(500)tick;
`else
    repeat(12)tick;
`endif
    if(sz!=count)$fatal;
   end
  end
  button=1;repeat(12)tick;if(!dut.rst||dut.array_busy||dut.array_done||tx!==1)$fatal;
  $display("COMPLETE");$finish;
 end
 initial #60000000 $fatal(1,"timeout");
endmodule
