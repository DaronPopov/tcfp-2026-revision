from pathlib import Path as P
import json,hashlib,subprocess
def sha(p):
 with P(p).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def save(p,data):P(p).write_text(json.dumps(data,indent=1)+'\n')
b=P('hardware/targets/basys3')
w=P.home()/'.cache/tcfp-h01'
src=[P(p) for p in (b/'sources').read_text().splitlines()]
assert len(src)==38
build=w/'release'
paths=src+[b/'board-constraints.xdc',*sorted((b/'vivado').glob('*.tcl'))]
save(b/'source-closure.json',dict(sources_in_order=list(map(str,src)),defines=[],includes=[],hashes={str(p):sha(p) for p in paths},simulation_define='H01_SIM substitutes 50 MHz fabric and locked only'))
bit=b/'bitstreams/H01-2X2.bit'
assert sha(bit)==sha(build/bit.name)
for t in ['release','checks','sign','bit','proof3','p1final']:assert P(f'results/{t}.exit').read_text().strip()=='0'
save(b/'profile.json',dict(profile='TCFP-H01-2X2-r1',revision=subprocess.check_output(['git','-C',P.home()/'TCFP','rev-parse','HEAD'],text=True).strip(),part='xc7a35tcpg236-1',vivado='2025.2 build 6299465',top='h01',SIDE=2,tiles=4,clock_Hz=50000000,ref_Hz=100000000,baud=115200,divider=434,encoding='8N1 big endian',closure=sha(b/'source-closure.json'),bitstream=str(bit.resolve()),sha256=sha(bit),jtag='0x0362d093',usb='210183BEA297',readback='if01',authority='separate exact approval required',schedule=[0x44a,0x42b,0x4c8]*2,span=142))
save('manifests/builds.json',{d:{str(p):sha(p) for p in sorted((w/d).glob('*')) if p.is_file() and p.suffix in ('.bit','.dcp','.rpt','.log','.jou')} for d in ('single','pair','release')})
