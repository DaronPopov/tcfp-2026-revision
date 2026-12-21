module q16_16_adder #(
    parameter WRAP = 0,
    parameter SUB = 0
) (
    input  wire signed [31:0] a,
    input  wire signed [31:0] b,
    output reg  signed [31:0] y
);
    wire signed [32:0] sum_ext;
    assign sum_ext = SUB ? ({a[31], a} - {b[31], b}) : {a[31], a} + {b[31], b};

    always @* begin
        if (WRAP != 0) begin
            y = sum_ext[31:0];
        end else begin
            case (sum_ext[32:31])
                2'b01: y = 32'sh7fffffff;
                2'b10: y = 32'sh80000000;
                default: y = sum_ext[31:0];
            endcase
        end
    end
endmodule
