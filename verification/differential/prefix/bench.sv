`timescale 1ns/1ps
module bench;
bit clk=0,rst=1,valid=0,stall=0;
reg [7:0] data=0;
wire tx,issue,busy,done;
wire [2:0] op;
wire [7:0] reply;
wire [127:0] obs;
system06 dut(clk,rst,valid,stall,data,tx,reply,issue,busy,done,op,obs);
always #5 clk=~clk;
integer t=0,i,k,l,b,j,f,id,delay_n,reset_n,salt;
reg [48:0] pulse;
reg accept;
always @(posedge clk) begin
 pulse<=dut.u_array.pulses;
 accept<=issue && dut.u_array.fsm_state==0 && !rst;
end
task tick;
begin
 @(negedge clk);
 t=t+1;
 if(issue) $display("I %0d %0d %0d",t,op,dut.u_cmd.prog_idx);
 if(accept) $display("A %0d",t);
 if(dut.u_array.step_start) $display("S %0d",t);
 if(!rst && |pulse) $display("C %0d %h %h %0d",t,pulse,dut.u_array.completed,dut.u_array.fsm_state);
 if(done)begin
   $write("D %0d",t);
   for(j=0;j<49;j=j+1) $write(" %h",dut.u_array.tile_state_out[j]);
   $display("");
 end
 if(tx) $display("T %0d %02h",t,reply);
 if(dut.load_en) $display("L %0d %h%h %h",t,dut.load_row,dut.load_col,dut.load_state);
 if(salt!=0) stall=((t*13+salt)%17<4); else stall=0;
end endtask
initial begin
 f=$fopen("stim","r");
 while($fscanf(f,"%d %d %d %d",id,reset_n,salt,delay_n)==4)begin
 t=0;
 $display("B %0d",id);
 rst=1;repeat(reset_n)tick;rst=0;tick;
 for(i=0;i<5;i=i+1)begin
 if($fscanf(f,"%d",l)!=1)$fatal;
 for(k=0;k<l;k=k+1)begin
 if($fscanf(f,"%d",b)!=1)$fatal;
 data=b;valid=1;tick;valid=0;repeat(3+delay_n)tick;
 end
 $display("P %0d %0d",i,t);
 repeat(12)tick;
 if(i==3) repeat(id<2 ? 8000:950)tick;
 if(i==4) repeat(id<2 ? 4000:3000)tick;
 end
 $display("E %0d",t);
 end
 $finish;
end
endmodule
