// P03 via P02, derivative of P01 cd15ae4 (unchanged signed semantics).
module p03_core #(parameter integer N=2,parameter integer LIVE=0,localparam integer M=N*N)(
 input wire clk,rst,valid,take,init_req,query,
 input wire [1:0] mode,input wire [7:0] expected,
 input wire [M-1:0] sel,flags,input wire [32*M-1:0] values,
 output wire ready,output reg response,error,configured,
 output reg [7:0] epoch, output wire [32*M-1:0] phases,
 output wire [M-1:0] pending,move,notify,meta,
 output reg [7:0] ticks,output reg cleared
);
 reg run;reg [1:0] rule;
 wire [M-1:0] bad,gate,changed,cut,del,flight;
 wire [32*M-1:0] bias;
 assign ready=!rst && !run && !response;
 wire accept=ready && valid;
 wire invalid=mode==3 || (init_req && query) ||
   (!init_req && (!configured || mode!=rule || expected!=epoch || (!query && |bad)));
 wire init=accept && !invalid && init_req;
 wire edit=accept && !invalid && !init_req && !query;
 wire rebuild=edit && rule==1 && |del;
 wire [M-1:0] send=notify | (cut & {M{edit}});
 wire sweep_next=(ticks<N)
`ifdef EARLY
      && (|notify)
`endif
      ;
 generate
 if(N!=2 && N!=7 && N!=8) begin:unsupported
   p03_invalid_size invalid_size();
 end
 for(genvar i=0;i<M;i=i+1)begin:site
   localparam integer U=(i+M-N)%M,W=i/N*N+(i+N-1)%N;
   localparam integer R=(i/N+i%N)%N;
   wire [31:0] v=values[32*i+:32];
   assign bad[i]=sel[i] && ((mode!=2 && v!=0 && v!=32'h7fffffff) ||
       (mode==1 ? !flags[i] : (flags[i] && R==N-1)));
   assign del[i]=changed[i] && v==0;
   p03_tile tile(sweep_next,|sel,LIVE!=0 || rule!=2,clk,rst,init,edit,rebuild,run,mode==1 || R<N-1,sel[i],flags[i],
     v,gate[U]?phases[32*U+:32]:32'b0,
     (gate[W] && rule!=1)?phases[32*W+:32]:32'b0,
     send[U] || (rule!=1 && send[W]),phases[32*i+:32],bias[32*i+:32],
     gate[i],pending[i],changed[i],notify[i],move[i],cut[i],meta[i],flight[i]);
 end
 endgenerate
 always @(posedge clk) begin
   if(rst) begin
     run<=0;response<=0;error<=0;configured<=0;epoch<=0;rule<=0;ticks<=0;cleared<=0;
   end else if(accept) begin
     error<=invalid;response<=invalid || query;run<=!invalid && !query;
     ticks<=1;cleared<=rebuild;
     if(init) begin configured<=1;rule<=mode;epoch<=0;end
     else if(edit) epoch<=epoch+1'b1;
   end else if(run) begin
     ticks<=ticks+1'b1;
`ifdef FIX
     if(ticks==N || !(|pending)
`ifdef EARLY
         || !(|notify)
`endif
       ) begin run<=0;response<=1;end
`else
     if(!(|pending) && !(|flight)) begin run<=0;response<=1;end
`endif
     else if(ticks>3*(N+1)) begin run<=0;response<=1;error<=1;configured<=0;end
   end else if(response && take) response<=0;
 end
endmodule
