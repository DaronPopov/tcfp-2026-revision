from pathlib import Path
import re
p=Path.home()/'.cache/tcfp-h04-r2/R1'
def read(n):return (p/(n+'.rpt')).read_text()
s=read('signed')
print(s.split('WNS(ns)')[1].splitlines()[2])
w=list(map(float,s.split('WNS(ns)')[1].splitlines()[2].split()))
assert min(w[0],w[4],w[8])>0 and not any(w[x] for x in (1,2,5,6,9,10))
for name in ('signed','outputs','outputs_max','hold25','monitor_min','monitor_max'):
 t=read(name)
 a=re.findall(r'Slack \(MET\)\s*:\s*([-\d.]+)ns',t)
 assert a and min(map(float,a))>0 and 'VIOLATED' not in t
 print(name,len(a),min(map(float,a)),*[l.strip() for l in t.splitlines() if l.strip().startswith(('Source:','Destination:'))][:2])
assert 'unconstrained_internal_endpoints (0)' in read('signed_check')
assert 'no_clock (0)' in read('signed_check') and 'no_input_delay (2)' in read('signed_check')
for k in ('drc','method'):
 assert not re.search(r'Critical Warning|\| Error |LUTAR-1',read(k),re.I)
assert re.search(r'False Path\s+2\s+2\s+0\s+0\s+0',read('cdc'))
assert re.search(r'rawclk\s+20.000',read('clocks'))
for pin,signal in [('W5','refclk'),('U18','btnC'),('U16','led'),('A18','uart_txd'),('B18','uart_rxd')]:
 assert re.search(pin+r' +\| '+signal+r' .*LVCMOS33',read('io'))
assert re.search('nets with routing errors.*: +0',read('nets'))
assert 'xc7a35tcpg236-1' in read('final')
print('PASS report checks')
