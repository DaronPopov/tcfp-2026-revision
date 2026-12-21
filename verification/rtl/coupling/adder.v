module q16_16_adder(input signed [31:0] a,b,output signed [31:0] y);
wire signed [33:0] total=$signed(a)+$signed(b);
wire signed [33:0] high=2147483647, low=-34'sd2147483648;
assign y=total>high?high:total<low?low:total;
endmodule
