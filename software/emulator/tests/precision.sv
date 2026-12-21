module precision;
reg clk=0,rst=1,start=0;
always #5 clk=!clk;
reg signed [31:0] a,b,c,d,e,f,g,h;
wire signed [31:0] y,z;
wire u,v;
tcfp_coupling_unit #(1) oldmac(clk,rst,start,a,b,c,d,e,f,g,h,1'b0,y,u);
tcfp_coupling_unit #(1) newmac(clk,rst,start,a,b,c,d,e,f,g,h,1'b1,z,v);
integer fileid,i;
initial begin
 fileid=$fopen("mac.in","r");
 @(negedge clk);
 while($fscanf(fileid,"%h%h%h%h%h%h%h%h",a,b,c,d,e,f,g,h)==8)begin
  rst=0;start=1;@(negedge clk);start=0;
  {a,b,c,d,e,f,g,h}='x;
  for(i=0;i<6;i=i+1)begin
   if({u,v}!==0)$fatal;
   @(negedge clk);
  end
  if({u,v}!==2'b11)$fatal;
  $display("%d %d",y,z);
 end
 $finish;
end
endmodule
