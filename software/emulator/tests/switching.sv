module switching;
reg clk=0,rst=1,start=0;
always #5 clk=!clk;
reg [31:0] p[0:3],w[0:3];
wire [31:0] h[0:3],s[0:3];
reg [1:0] profile;
genvar i;
generate for(i=0;i<4;i=i+1) begin
 q16_16_tanh_lut lut(p[i],h[i]);
 assign s[i]=profile[0]?h[i]:p[i];
end endgenerate
wire done;
wire [31:0] result;
tcfp_coupling_unit #(1) mac(clk,rst,start,s[0],s[1],s[2],s[3],w[0],w[1],w[2],w[3],|profile,result,done);
integer fd,j;
initial begin
 fd=$fopen("switch.in","r");
 @(negedge clk);rst=0;
 while($fscanf(fd,"%h%h%h%h%h%h%h%h%h",profile,p[0],p[1],p[2],p[3],w[0],w[1],w[2],w[3])==9)begin
  start=1;@(negedge clk);start=0;
  profile='x;
  for(j=0;j<4;j=j+1)begin p[j]='x;w[j]='x;end
  repeat(6)begin if(done!==0)$fatal;@(negedge clk);end
  if(done!==1)$fatal;
  $display("%h",result);
 end
 $finish;
end
endmodule
