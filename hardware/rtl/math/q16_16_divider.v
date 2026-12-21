module q16_16_divider (
    input  wire signed [31:0] a,
    input  wire signed [31:0] b,
    output reg  signed [31:0] y
);
    localparam signed [63:0] MAX_Q16_16_64 = 64'sh000000007fffffff;
    localparam signed [63:0] MIN_Q16_16_64 = 64'shffffffff80000000;

    reg signed [63:0] dividend;
    reg signed [63:0] quotient;

    always @* begin
        if (b == 32'sd0) begin
            if (a[31] == 1'b0) begin
                y = 32'sh7fffffff;
            end else begin
                y = 32'sh80000000;
            end
        end else begin
            dividend = {{32{a[31]}}, a} <<< 16;
            quotient = dividend / b;

            if (quotient > MAX_Q16_16_64) begin
                y = 32'sh7fffffff;
            end else if (quotient < MIN_Q16_16_64) begin
                y = 32'sh80000000;
            end else begin
                y = quotient[31:0];
            end
        end
    end
endmodule
