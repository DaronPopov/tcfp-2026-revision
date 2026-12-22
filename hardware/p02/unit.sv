module unit_test;
 reg clk=0,rst=1,edit=0,run=0,arrive=0;
 reg [31:0] a,b,c;
 wire [31:0] x,bias;
 wire flight,gate,pending,changed,notify,move,cut,meta;
 p02_tile dut(clk,rst,1'b0,edit,1'b0,run,1'b1,1'b1,1'b1,c,a,b,arrive,x,bias,gate,pending,changed,notify,move,cut,meta,flight);
 task tick; begin #1 clk=1; #1 clk=0; end endtask
 function automatic longint clip(input longint v);
   clip=v>2147483647?2147483647:v< -64'sd2147483648?-64'sd2147483648:v;
 endfunction
 integer i; longint expected;
 initial begin
   tick;rst=0;
   for(i=0;i<10000;i=i+1)begin
     a=$random;b=$random;c=$random;edit=1;run=0;arrive=1;tick;
     expected=clip(clip(longint'($signed(a))+longint'($signed(b)))+longint'($signed(c)));
     edit=0;run=1;arrive=0;tick;if(!flight || pending || move)$fatal;tick;arrive=1;tick;
     if(x!==expected[31:0] || !pending || move)$fatal;
     arrive=0;repeat(3)tick;if(pending || move || flight)$fatal;
   end
   $display("10000 tile cases passed");
 end
endmodule
