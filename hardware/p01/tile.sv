module p01_tile(
 input wire clk,rst,init,edit,rebuild,run,default_gate,selected,new_gate,
 input wire [31:0] value,north,west,
 input wire arrive,
 output reg [31:0] x,bias,
 output reg gate,pending,
 output wire changed,notify,move,cut,meta
);
 function automatic [31:0] sat(input signed [31:0] a,b);
   reg signed [32:0] s;
   begin
     s={a[31],a}+{b[31],b};
     sat=(s[32]==s[31])?s[31:0]:(s[32]?32'h80000000:32'h7fffffff);
   end
 endfunction
 wire [31:0] result=sat(sat(north,west),bias);
 assign changed=selected && value!=bias;
 assign cut=selected && new_gate!=gate;
 assign move=run && pending && x!=result;
 assign notify=gate && move;
 wire next_pending=rebuild ? |(selected?value:bias) :
       (edit && changed) || arrive;
 assign meta=init || (edit && selected) || (pending!=next_pending);
 always @(posedge clk) begin
   if(rst || init) begin
     bias<=0; gate<=default_gate; pending<=0; x<=0;
   end else begin
     if(edit && selected) begin bias<=value; gate<=new_gate; end
     if(rebuild) x<=0;
     else if(move) x<=result;
     if(pending!=next_pending) pending<=next_pending;
   end
 end
endmodule
