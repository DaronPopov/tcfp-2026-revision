module capabilities;
reg clk=0,rst=1,valid=0,ab=0,ad=0;
reg [7:0] rx;
wire [7:0] tx;
wire ts,launch;
reg [159:0] reply;
integer n,k;
always #5 clk=!clk;
tcfp_cmd_interface u(.clk(clk),.rst(rst),.rx_valid(valid),.rx_error(1'b0),.rx_data(rx),.tx_start(ts),.tx_data(tx),.tx_busy(1'b0),.array_busy(ab),.array_done(ad),.array_start(launch),.step_count(16'd1),.global_converged(1'b0),.read_state(128'd0));
always @(posedge clk)begin
 if(ts)begin reply={reply[151:0],tx};n=n+1;end
 ad<=ab;ab<=launch;
end
task tick;begin @(negedge clk);end endtask
task pkt(input integer len,input [255:0] bytes,input integer size,input [159:0] expected);
integer i;
begin
 reply=0;n=0;
 for(i=len-1;i>=0;i=i-1)begin rx=bytes>>(8*i);valid=1;tick;valid=0;repeat(4)tick;end
 repeat(150)tick;
 $display("packet %h %d %h %d %h %b",bytes,size,expected,n,reply,n==size && reply===expected);if(n!=size || reply!==expected)$fatal;
end endtask
initial begin
 tick;tick;rst=0;tick;
 pkt(2,'h521d,4,'h04010000);
 pkt(6,'h571d04010003,1,6);
 pkt(2,'h521d,4,'h04010003);
 pkt(6,'h571d04010004,1,6);
 pkt(2,'h521d,4,'h04010003);
 pkt(6,'h571d00000000,1,6);
 pkt(2,'h521d,4,'h04010003);
 rst=1;tick;rst=0;tick;
 pkt(2,'h521d,4,'h04010000);
 $finish;
end
endmodule
