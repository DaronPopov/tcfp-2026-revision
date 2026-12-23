// Boolean live-only specialization of P03. Port pin p carries old state and
// same-edge commit strobe. The receiving pending register coalesces arrivals.
module g01_tile #(parameter D=4)(
 input wire clk,rst,init,edit,rebuild,run,sweep_next,any_edit,selected,value,forward,
 input wire [D-1:0] data,arrivals,mask,
 output reg x,bias,pending,
 output wire move,notify,meta);
 wire reach=bias || |(data & mask);
 assign move=run && pending && (x!=reach);
 assign notify=forward && move;
`ifdef FIX
 wire again=edit ? any_edit : run && pending && sweep_next;
`else
 wire again=rebuild ? (selected ? value : bias) :
            (edit && selected && value!=bias) || |(arrivals & mask);
`endif
 assign meta=pending || init || (edit && selected) || (pending!=again);
 always @(posedge clk) begin
   if(rst || init) begin x<=0;bias<=0;pending<=0;end
   else begin
     if(edit && selected)bias<=value;
     if(rebuild)x<=0;
     else if(move)x<=reach;
     if(pending!=again)pending<=again;
   end
 end
endmodule

module g01_core #(parameter N=2,localparam M=N*N)(
 input wire clk,rst,valid,start,ring,
 input wire [7:0] expected,
 input wire [M-1:0] sel,frame,
 output reg response,error,configured,
 output reg [7:0] epoch, output wire [M-1:0] x,pending,move,notify,meta,
 output reg [7:0] ticks,output reg cleared);
 `include "ports.svh"
 reg run,cyclic;
 wire [M-1:0] bias;
 wire accept=!rst && !run && !response && valid;
 wire invalid=!start && (!configured || ring!=cyclic || expected!=epoch);
 wire init=accept && start;
 wire edit=accept && !invalid && !start;
 wire rebuild=edit && cyclic && |(sel & bias & ~frame);
 wire [7:0] cap=cyclic ? CYCLIC_CAP : N;
 wire sweep_next=(ticks<cap) && (|notify);
 for(genvar i=0;i<M;i=i+1)begin:site
   wire [D-1:0] data,arrivals;
   wire [D-1:0] mask=cyclic ? C_MASK[i*D+:D] : R_MASK[i*D+:D];
   for(genvar p=0;p<D;p=p+1)begin:pin
     localparam integer U=SOURCE[(i*D+p)*IW+:IW];
     assign data[p]=x[U];
     assign arrivals[p]=notify[U];
   end
   g01_tile #(.D(D)) tile(clk,rst,init,edit,rebuild,run,sweep_next,|sel,sel[i],frame[i],
     cyclic ? C_SEND[i] : R_SEND[i],data,arrivals,mask,
     x[i],bias[i],pending[i],move[i],notify[i],meta[i]);
 end
 always @(posedge clk)begin
   if(rst)begin
     run<=0;response<=0;error<=0;configured<=0;epoch<=0;cyclic<=0;ticks<=0;cleared<=0;
   end else if(accept)begin
     error<=invalid;response<=invalid;run<=!invalid;ticks<=1;cleared<=rebuild;
     if(init)begin configured<=1;cyclic<=ring;epoch<=0;end
     else if(edit)epoch<=epoch+1'b1;
   end else if(run)begin
     ticks<=ticks+1'b1;
`ifdef FIX
     if(!(|pending) || !sweep_next)begin run<=0;response<=1;end
`else
     if(!(|pending))begin run<=0;response<=1;end
`endif
     else if(ticks>3*(N+1))begin run<=0;response<=1;error<=1;configured<=0;end
   end else if(response)response<=0;
 end
endmodule
