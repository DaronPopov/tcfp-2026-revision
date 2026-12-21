module gridtrace;
reg clk=0,rst=1,start=0,load=0;
always #5 clk=!clk;
task tick;begin @(negedge clk);end endtask
reg [127:0] x;
reg [3:0] r,c;
integer n,tag,op,it,m,ia,ib,id,en,amp,ph,lo,eps,th,a,b,d,e,lim,abort_at;
wire done,busy,cv;
wire [15:0] count;
tcfp_toroidal_array #(7,7) u(clk,rst,start,lim[15:0],a,b,d,e,tag[7:0],op[2:0],it[7:0],m[0],ia[1:0],ib[1:0],id[1:0],en[0],amp,ph[7:0],lo,eps,th[2:0],load,r,c,x,r,c,,done,busy,cv,count);
integer i,t,f,rc;
reg [48:0] prior;
initial begin
 f=$fopen("grid.dat","r");n=0;
 while($fscanf(f,"%h%h%h%h%h%h%h%h%h%h%h%h%h%h%h%h%h%h%h",tag,op,it,m,ia,ib,id,en,amp,ph,lo,eps,th,a,b,d,e,lim,abort_at)==19)begin
 rst=1;tick;rst=0;load=1;
 for(i=0;i<49;i=i+1)begin
  if($fscanf(f,"%h",x)!=1)$fatal;
  r=i/7;c=i%7;tick;
 end
 load=0;prior=0;
 for(t=0;t<2000;t=t+1)begin
  start=t==0 || t==3;rst=abort_at!=0 && t==abort_at;
  tick;
  $display("%h %h %h %h %h %h %h %h",n,t,{busy,done,cv,u.couple_start,u.step_start,u.fsm_state},count,u.pulses,u.completed,u.gen_row[0].gen_col[0].u_tile.u_core.div_start,u.gen_row[0].gen_col[0].u_tile.u_core.div_done);
  for(i=0;i<49;i=i+1)if(prior[i]||rst)$display("%h",u.tile_state_out[i]);
  prior=u.pulses;
  if(done||rst)t=2000;
 end
 if(!done&&!rst)$fatal;
 start=0;tick;n=n+1;
 end
 $display("end %d",n);$finish;
end
endmodule
