`timescale 1ns/1ps
module test_lut;
 reg [3:0] b=0;
 wire o;
 LUT4 #(.INIT(16'h0001)) lut(o,b[0],b[1],b[2],b[3]);
 initial begin #1;$display("static %b",o);b=1;#1;b=0;#1;$display("transition %b",o);end
endmodule
