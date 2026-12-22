`timescale 1ps/1ps
module cone;
reg clk=0,rst=1;
h02_timer timer(.clk(clk),.rst(rst),.p_0_in(!rst));
always #10000 clk=!clk;
initial begin
 repeat(40)@(negedge clk);
 for(integer e=1;e<=2;e=e+1) begin
 rst=0;
 repeat(10038)@(negedge clk);
 if(timer.usable!==0)$fatal;
 repeat(2)@(negedge clk);
 $display("delay %d epoch %h armed %b exhausted %b usable %b",timer.delay_count_reg,timer.epoch_reg,timer.armed,timer.exhausted_reg_n_0,timer.usable);
 if(timer.usable!==1||timer.epoch_reg!==e)$fatal;
 rst=1; repeat(12)@(negedge clk);
 end
 $finish;
end
endmodule
