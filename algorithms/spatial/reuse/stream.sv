module stream;
 reg clk=0,button=1,valid=0;
 reg [7:0] data;
 always #5 clk=!clk;
 wire tx;
`ifdef SMALL
 localparam N=2;
 wire led;
 h01 dut(clk,button,1'b1,tx,led);
`else
 localparam N=7;
 wire [15:0] led;
 tcfp_a200t_top dut(clk,button,1'b1,tx,led);
`endif
 task grid;
   integer a;
   begin
     for(a=0;a<N*N;a=a+1)$write(" %032h",dut.u_array.tile_state_out[a]);
     $display("");
   end
 endtask
 integer cycle=0,count=0,k;
 always @(negedge clk) begin
   cycle=cycle+1;
   if(!dut.rst) begin
     if(^{dut.array_start,dut.array_done,dut.tx_start,dut.u_array.pulses}===1'bx)$fatal;
     if(dut.array_start)begin
       $write("I %0d %08h",cycle,dut.u_cmd.prog_curr_word);
       grid;
     end
     if(dut.load_en)$display("L %x%x %032h",dut.load_row,dut.load_col,dut.load_state);
     if(dut.u_array.step_start)$display("S %0d",cycle);
     if(|dut.u_array.pulses)$display("P %0d %h",cycle,dut.u_array.pulses);
     if(dut.array_done)begin
       $write("D %0d",cycle);
       for(k=0;k<N*N;k=k+1)$write(" %032h",dut.u_array.tile_state_out[k]);
       $display("");
     end
     if(dut.tx_start) begin $display("T %02h",dut.tx_data);count=count+1;end
   end
 end
 integer file,num,id,j,len,goal,i,b;
 initial begin
   file=$fopen("stim","r");
   force dut.rx_valid=valid;force dut.rx_data=data;force dut.tx_busy=0;
   repeat(8)@(negedge clk);button=0;
   wait(!dut.rst);repeat(10080)@(negedge clk);
   while($fscanf(file,"%d",id)==1)begin
     $display("B %0d",id);
     if($fscanf(file,"%d",num)!=1)$fatal;
     for(j=0;j<num;j=j+1)begin
       if($fscanf(file,"%d %d",len,goal)!=2)$fatal;
       goal=goal+count;
       for(i=0;i<len;i=i+1)begin
         if($fscanf(file,"%d",b)!=1)$fatal;
         data=b;valid=1;@(negedge clk);valid=0;repeat(3)@(negedge clk);
       end
       wait(count>=goal);repeat(12)@(negedge clk);
       if(count!=goal)$fatal;
     end
   end
   $display("COMPLETE");$finish;
 end
 initial #60000000 $fatal(1,"deadline");
endmodule
