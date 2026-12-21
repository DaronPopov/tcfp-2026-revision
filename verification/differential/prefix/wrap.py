from pathlib import Path
base=Path('../NER-04/emulator/tests/mapped.sv').read_text()
ports=base[base.index('    wire        array_start'):base.index('integer t=')]
Path('verification/system.v').write_text('''module system06(input clk,rst,rx_valid,tx_busy,input [7:0] rx_data,
output tx_start,output [7:0] tx_data,output issue,busy,done,output [2:0] op,
output [127:0] observed);
wire rx_error=0;
'''+ports+'''
assign issue=array_start;
assign busy=array_busy;
assign done=array_done;
assign op=opcode;
assign observed=read_state;
endmodule
''')
