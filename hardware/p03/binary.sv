// Lossless Boolean specialization for the two A08 reachability languages.
// The one-entry replay slot and full snapshot are inside the shared shell.
module p03_binary #(parameter integer N=7,localparam integer M=N*N)(
 input wire clk,rst,valid,take,init_req,query,ring,
 input wire [7:0] expected,
 input wire [M-1:0] sel,flags,active,
 output wire ready,response,error,configured,cleared,
 output wire [7:0] epoch,ticks,
 output wire [M-1:0] pending,move,notify,meta,result);
 wire [32*M-1:0] values,phases;
 for(genvar i=0;i<M;i++)begin
   assign values[32*i+:32]={1'b0,{31{active[i]}}};
   assign result[i]=phases[32*i];
 end
 p03_shell #(.N(N),.BINARY(1)) replay(clk,rst,valid,take,init_req,query,{1'b0,ring},
   expected,sel,flags,values,ready,response,error,configured,epoch,phases,
   pending,move,notify,meta,ticks,cleared);
endmodule
