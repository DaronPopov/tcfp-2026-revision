from pathlib import Path
import difflib
a=Path.home()/'TCFP-H02/hardware/targets/basys3-h02'
b=Path('profiles/H03-R').resolve()
changes=[]
for p in (a/'rtl').glob('*.v'):
 old=s=p.read_text()
 def edit(x,y):
  global s
  assert s.count(x)==1,x
  s=s.replace(x,y)
 if p.name=='h02_timer.v':
  edit('output wire [31:0] word);','output wire [31:0] word,output reg admitted);')
  edit('reg resetting=0,prev','reg exhausted=0,prev')
  edit('resetting<=rst;', 'admitted<=!rst && ready && !exhausted && epoch!=0;')
  edit("   if(!resetting) epoch<=epoch+1'b1;",'')
  edit('48303201','48303301')
  edit('37: origin<=tick[13:0];',"""37: begin
     origin<=tick[13:0];
     if(&epoch) exhausted<=1;
     else epoch<=epoch+1'b1;
    end""")
  edit("seq<=seq+1'b1;", "if(!(&seq)) seq<=seq+1'b1;")
  edit('wire invalid=bad','wire invalid=!admitted||bad')
 if p.name=='tcfp_cmd_interface.v':
  edit('input wire [3:0] taps, input wire fire,','input wire [3:0] taps, input wire fire, output wire admitted,')
  edit('array_done,mi,mw);','array_done,mi,mw,admitted);')
 if p.name=='h01.v':
  edit('wire       rx_valid, rx_error;', 'wire       rx_valid, rx_error, admitted;')
  edit('.rst       (rst),\n        .rx_serial','.rst       (rst || !admitted),\n        .rx_serial')
  edit('u_cmd (.taps','u_cmd (.admitted(admitted),.taps')
  edit('.rx_valid(rx_valid), .rx_error(rx_error),','.rx_valid(rx_valid && admitted), .rx_error(rx_error && admitted),')
 (b/'rtl'/p.name).write_text(s)
 changes+=difflib.unified_diff(old.splitlines(True),s.splitlines(True),str(p),str(b/'rtl'/p.name))
(b/'changes.diff').write_text(''.join(changes))
(b/'sources').write_text((a/'sources').read_text().replace(str(a),str(b)))
