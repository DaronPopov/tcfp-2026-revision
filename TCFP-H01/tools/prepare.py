import pathlib,json,hashlib,difflib
P=pathlib.Path
r=P.home()/'TCFP';d=P('hardware/targets/basys3')
a=json.loads((r/'manifests/source-closure.json').read_text())['ordered']
ls=[]
for x in a:
 p=r/x['canonical']
 assert hashlib.sha256(p.read_bytes()).hexdigest()==x['sha256']
 if p.suffix=='.v':ls.append(str(p))
s=(r/'hardware/rtl/top/tcfp_basys3_top.v').read_text()
v='''\u0060default_nettype none
module h01 #(parameter SIDE=2)(
 input wire refclk, btnC, uart_rxd, output wire uart_txd, led);
 wire clk, locked;
''' + chr(96)+'''ifdef H01_SIM
 assign clk=refclk;
 assign locked=1;
''' + chr(96)+'''else
 wire fb, rawclk;
 PLLE2_BASE #(.CLKIN1_PERIOD(10.0),.DIVCLK_DIVIDE(1),.CLKFBOUT_MULT(10),.CLKOUT0_DIVIDE(20))
 pll(.CLKIN1(refclk),.PWRDWN(1'b0),.RST(1'b0),.CLKFBIN(fb),.CLKFBOUT(fb),.CLKOUT0(rawclk),.LOCKED(locked));
 BUFG g(.I(rawclk),.O(clk));
''' + chr(96)+'''endif
 localparam CLKS_PER_BIT=434;
 (* ASYNC_REG="TRUE" *) reg [1:0] button=3, good=0;
 reg [18:0] settle=0;
 always @(posedge clk) begin
   button <= {button[0],btnC};
   good <= {good[0],locked};
   if(button[1] || !good[1]) settle<=0;
   else if(!settle[18]) settle<=settle+1'b1;
 end
 wire rst=!settle[18];
 reg [24:0] beat=0;
 always @(posedge clk) if(rst) beat<=0; else beat<=beat+1'b1;
 assign led=beat[24];
''' +s[s.index('    // ---- UART RX'):s.index('    // ---- LED mapping')].replace('.ROWS(2)', '.ROWS(SIDE)').replace('.COLS(2)', '.COLS(SIDE)').replace('2x2 Toroidal','Reduced Toroidal')+'endmodule\n'+chr(96)+'default_nettype wire\n'
p=d/'rtl/h01.v';p.write_text(v)
(d/'wrapper.diff').write_text(''.join(difflib.unified_diff(s.splitlines(True),v.splitlines(True),'tcfp_basys3_top.v','h01.v')))
ls.append(str(p.resolve()))
(d/'sources').write_text('\n'.join(ls)+'\n')
for name,a,b in [('io/tcfp_cmd_interface.v','always @(posedge clk or posedge rst)','always @(posedge clk)'),('core/tcfp_iterative_core.v','    wire signed [31:0] s4_op_effective_w;\n','')]:
 p=r/'hardware/rtl'/name
 s=p.read_text();assert s.count(a)==1
 v=s.replace(a,b)
 if not b:v=v.replace('    wire signed [31:0] phase_plus_coupling;',a+'    wire signed [31:0] phase_plus_coupling;')
 q=d/'rtl'/p.name;q.write_text(v)
 (d/(p.name+'.diff')).write_text(''.join(difflib.unified_diff(s.splitlines(True),v.splitlines(True),str(p),str(q))))
 ls[ls.index(str(p))]=str(q.resolve())
(d/'sources').write_text('\n'.join(ls)+'\n')
