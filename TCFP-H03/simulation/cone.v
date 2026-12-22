`timescale 1ps/1ps
module cone;
reg clk=0,rst=1;
wire admitted;
h02_timer timer(.clk(clk),.rst(rst),.p_0_in(!rst),.admitted_reg_0(admitted));
always #10000 clk=!clk;
initial begin
 repeat(40)@(negedge clk);
 repeat(2) begin
 rst=0;
 repeat(10039)@(negedge clk);
 $display("delay %h epoch %h admitted %b exhausted %b",timer.delay_count_reg,timer.epoch_reg,admitted,timer.exhausted_reg_n_0);
 if(admitted!==0)$fatal;
 @(negedge clk);
 $display("epoch %h admitted %b",timer.epoch_reg,admitted);
 if(admitted!==1)$fatal;
 rst=1; repeat(12)@(negedge clk);
 end
 $finish;
end
endmodule
