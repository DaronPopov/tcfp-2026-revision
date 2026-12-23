module rule(input clk,input [7:0] data,arrivals,mask,
    input init,edit,rebuild,run,selected,value,forward,rst);
 wire x,bias,pending,move,notify,meta;
 g01_tile #(.D(8)) dut(clk,rst,init,edit,rebuild,run,1'b0,1'b0,selected,value,
   forward,data,arrivals,mask,x,bias,pending,move,notify,meta);
 reg want,dirty,old_bias,past=0;
 reg hit,arrive;
 always @* begin
   hit=bias;arrive=0;
   for(integer i=0;i<8;i=i+1)if(mask[i])begin
     hit=hit||data[i];arrive=arrive||arrivals[i];
   end
   assert(move==(run && pending && (x^hit)));
   assert(notify==(move && forward));
   if(past)begin assert(x==want);assert(pending==dirty);assert(bias==old_bias);end
 end
 always @(posedge clk) begin
   past<=1;
   want<=(rst || init || rebuild)?0:((run && pending)?hit:x);
   old_bias<=(rst || init)?0:((edit && selected)?value:bias);
   dirty<=(rst || init)?0:(rebuild?(selected?value:bias):(arrive || (edit && selected && (value^bias))));
 end
endmodule
