module extras;
reg clk=0,rst=1,start=0,launch=0,go=0;
always #5 clk=!clk;
task tick; begin @(negedge clk); end endtask
integer f,n,k;
reg [31:0] a,b,e,h,j,l,m,q,r,c;
wire [31:0] subwrap; q16_16_adder #(.SUB(1),.WRAP(1)) sw(a,b,subwrap);
wire [31:0] add,wr,sub,mul,wm,nar,d,mp,dp,si,th;
wire db,dd;
q16_16_adder aa(a,b,add);
q16_16_adder #(.SUB(1)) ss(a,b,sub);
q16_16_adder #(1) aw(a,b,wr);
q16_16_multiplier mm(a,b,mul);
q16_16_multiplier #(1) mw(a,b,wm);
q16_16_multiplier_pipe pm(clk,a,b,mp);
q16_16_multiplier_narrow nn(clk,a,b,nar);
q16_16_divider dv(a,b,d);
q16_16_divider_pipe pd(clk,rst,start,a,b,dp,db,dd);
q16_16_sine_lut sl(a[7:0],si);
q16_16_tanh_lut tl(b,th);
reg [127:0] x,y;
wire [127:0] z;
reg [7:0] tag,it,step;
reg [2:0] op;
reg mode,en,cv;
reg [1:0] ia,ib,id;
reg [31:0] amp,lo,eps;
wire conv,busy,done;
tcfp_iterative_core u(clk,rst,launch,x,tag,op,it,mode,ia,ib,id,en,amp,step,lo,eps,z,conv,busy,done);
wire [31:0] cy;
wire cd;
tcfp_coupling_unit cu(clk,rst,go,a,b,e,h,j,l,m,q,en,cy,cd);
initial begin
 tick;tick;rst=0;
 f=$fopen("arith.in","r");
 while($fscanf(f,"%h%h",a,b)==2)begin
 start=1;tick;start=0;k=0;
 while(dd!==1 && k<51)begin tick;k=k+1;end
 if(dd!==1||mp!==mul||dp!==d)$fatal;
 $display("%h %h %h %h %h %h %h %h %h %h",a,b,add,wr,sub,mul,wm,nar,d,k);
 end
 f=$fopen("cores.in","r");
 while($fscanf(f,"%h%h%h%h%h%h%h%h%h%h%h%h%h",x,tag,op,it,mode,ia,ib,id,en,amp,step,lo,eps)==13)begin
 launch=1;tick;launch=0;k=0;
 while(done!==1&&k<16000)begin tick;k=k+1;end
 if(done!==1||busy!==0)$fatal;
 $display("%h %h %h %h %h %h %h %h %h %h %h %h %h %h %h %h",x,tag,op,it,mode,ia,ib,id,en,amp,step,lo,eps,z,conv,k);
 end
 $finish;
end
endmodule
