from pathlib import Path
a=Path.home()/'TCFP-H01/hardware/targets/basys3'
b=Path('hardware/targets/basys3-h02').resolve()
sources=(a/'sources').read_text().splitlines()
for i,path in enumerate(sources):
 p=Path(path)
 if p.stem not in ['h01','tcfp_toroidal_array','tcfp_cmd_interface']:continue
 s=p.read_text()
 def sub(x,y):
  global s
  assert s.count(x)==1,x
  s=s.replace(x,y)
 if p.stem=='h01':
  sub('    tcfp_cmd_interface u_cmd (','    wire [3:0] taps; wire fire;\n    tcfp_cmd_interface u_cmd (.taps(taps),.fire(fire),')
  sub(') u_array (',') u_array (.taps(taps),.fire(fire),')
 elif p.stem=='tcfp_toroidal_array':
  sub('    input  wire        clk,','    output wire [3:0] taps, output wire fire,\n    input  wire        clk,')
  sub('    wire all_done =','    assign taps=pulses; assign fire=step_start;\n    wire all_done =')
 else:
  sub('    output reg         tx_start,','    input wire [3:0] taps, input wire fire,\n    output reg         tx_start,')
  sub('    reg array_done_sticky;',"""    reg array_done_sticky;
    reg [4:0] mi;
    wire [31:0] mw;
    h02_timer timer(clk,rst,prog_busy,array_start,array_busy,fire,taps,array_done,mi,mw);""")
  sub('            proto_state       <= P_IDLE;',"""            mi <= 0;
            proto_state       <= P_IDLE;""")
  sub('                P_IDLE: begin',"""                6'd53: if (!resp_pending) begin
                    queue_word_response(mw);
                    if(mi==23) proto_state<=P_IDLE;
                    else mi<=mi+1'b1;
                end
                P_IDLE: begin""")
  sub('if (rx_data == CMD_WRITE) begin',"""if (rx_data == 8'h4d && !prog_busy && !array_busy && !resp_pending) begin
                            mi <= 0;
                            proto_state <= 6'd53;
                        end else if (rx_data == CMD_WRITE) begin""")
 out=b/'rtl'/p.name
 out.write_text(s)
 sources[i]=str(out)
(b/'sources').write_text('\n'.join([str(b/'rtl/h02_timer.v')]+sources)+'\n')
