"""Linux only. One authorized action per process, no auto-selection or retries."""
from window import establish
import array,datetime,fcntl,hashlib,json,os,select,statistics,subprocess,sys,termios,time
from pathlib import Path
from contextlib import contextmanager
P=Path
serial='210183BEA297'
port='/dev/serial/by-id/usb-Digilent_Digilent_USB_Device_'+serial+'-if01-port0'
bit=P('profiles/H05-C/bitstreams/H05-C.bit')
def require(ok,msg):
 if not ok:raise RuntimeError(msg)
def sha(f):return hashlib.sha256(P(f).read_bytes()).hexdigest()
def log(**kw):
 print(json.dumps(dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),**kw)),file=out,flush=True)
def identity():
 for n in (0,1):
  path=port.replace('if01',f'if0{n}')
  md=subprocess.check_output(['udevadm','info','-q','property','-n',path],text=True).splitlines()
  for kv in ['ID_VENDOR_ID=0403','ID_MODEL_ID=6010','ID_SERIAL_SHORT='+serial,'ID_USB_INTERFACE_NUM=0'+str(n)]:require(kv in md,kv)
  require(subprocess.run(['fuser',path]).returncode==1,'port occupied')
 require(subprocess.run(['pgrep','-x','hw_server|xsdb|openFPGALoader']).returncode==1,'another debug client')
@contextmanager
def uart():
 fd=os.open(port,os.O_RDWR|os.O_NOCTTY|os.O_NONBLOCK)
 prev=None
 try:
  fcntl.ioctl(fd,termios.TIOCEXCL)
  prev=termios.tcgetattr(fd)
  cfg=termios.tcgetattr(fd)
  cfg[:6]=[0,0,termios.CS8|termios.CREAD|termios.CLOCAL,0,termios.B115200,termios.B115200]
  cfg[6][termios.VMIN]=0;cfg[6][termios.VTIME]=0
  termios.tcsetattr(fd,termios.TCSANOW,cfg)
  require(termios.tcgetattr(fd)[4:6]==[termios.B115200]*2,'baud')
  yield fd
 finally:
  if prev:termios.tcsetattr(fd,termios.TCSANOW,prev)
  os.close(fd);log(closed=now())
from records import decode,reference
now=time.monotonic_ns
def exchange(fd,j,p,a,b=None):
 prepared=now()
 if select.select([fd],[],[],.002)[0]:
  log(unexpected=os.read(fd,1024).hex());raise RuntimeError('stale input')
 log(sample=j,packet=p,tx=a.hex(),prepared=prepared)
 start=now()
 require(os.write(fd,a)==len(a),'partial write')
 queued=now();buf=b'';first=None
 size=96 if b is None else len(b)
 while len(buf)<size:
  left=.65-(now()-start)/1e9
  if left<=0 or not select.select([fd],[],[],left)[0]:break
  data=os.read(fd,1024)
  if not data:break
  if first is None:first=now()
  log(chunk=data.hex(),ns=now(),transaction=j,part=p)
  buf+=data
 end=now()
 log(sample=j,packet=p,rx=buf.hex(),start=start,queued=queued,first=first,end=end)
 require(len(buf)==size and (b is None or buf==b),'length or value mismatch')
 return buf
def jtag(*args):
 cmd=['openFPGALoader','-c','digilent','--ftdi-serial',serial,'--freq','1000000',*args]
 log(command=cmd,ns=now())
 p=subprocess.run(cmd,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,timeout=45,text=True)
 log(output=p.stdout,rc=p.returncode,ns=now())
 require(p.returncode==0,'JTAG failure')
 return p.stdout
def configure():
 import re
 chain=jtag('--detect')
 require(chain.count('idcode')==1 and '0x362d093' in chain,'chain')
 require(sha(bit)==digest,'image drift')
 load_start=now()
 jtag('-m','-v',str(bit.resolve()))
 stamp=now()
 status=jtag('--read-register','STAT')
 for key,val in [('CRC Error','No CRC error'),('ID Error','No ID error'),('XADC Over temp','0x0'),('Done','0x1'),('EOS','0x1'),('GWE','0x1'),('INIT Complete','0x1')]:
  require(re.search('^'+key+r'\s+'+val+r'\s*$',status,re.M),'STAT '+key)
 return stamp,load_start
def session(kind,tag,delay):
 global out
 require(kind in ['powered','cold','warm','reconnect','replay'],'category')
 require(tag.isalnum() and delay in (0,100),'identity')
 path=P('physical/raw')/(tag+'.jsonl')
 previous=sorted(path.parent.glob('*.jsonl'),key=lambda f:f.stat().st_mtime_ns)
 require((kind,tag,delay)==('warm','tworeset',0),'scope')
 require([p.stem for p in previous]==['powered1','warm1','postreset'],'history')
 rejected=list(map(json.loads,previous.pop().open()))
 require(rejected[-1].get('failure')=='length or value mismatch','rejection')
 require([r['tx'] for r in rejected if 'tx'in r]==['521d','76','65'],'queries')
 require([r['rx'] for r in rejected if 'rx'in r]==['04010000','d22e2737','00000003'],'response')
 aborted=list(map(json.loads,previous[-1].open()))
 require(aborted[-1].get('failure')=='passive deadline' and not any({'tx','rx','passive','command'} & r.keys() for r in aborted),'abort')
 previous.pop()
 prior=None
 if previous:
  prior=json.loads(previous[-1].read_text().splitlines()[-1])
  require(prior.get('passed'),'prior failure')
 with path.open('x') as out:
  log(profile='H05-C',tag=tag,category=kind,delay_ms=delay,port=port,device=serial,bitstream=digest,clock=50000000,baud=115200,host=os.uname().nodename,seed=601,ns=now())
  try:
   identity()
   fresh=kind in ('powered','cold')
   if not fresh:require(prior,'need prior session')
   epoch=1 if fresh else prior['epoch']+2
   initial=fresh or kind=='warm'
   seq=0 if initial else prior['seq']
   last=0 if initial else prior['last']
   log(runner=sha(__file__),window=sha("physical/window.py"))
   log(open_ns=now())
   with uart() as fd:
    log(owner_resets_before_open=2,coverage_gap=True)
    stamp=establish(fd,tag,'reconnect',delay,log,configure)
    expected=0x04010000
    if not initial:
     rows=list(map(json.loads,previous[-1].open()))
     i=[row['fixture'] for row in rows if 'fixture'in row][-1]
     setup=bytes.fromhex(cases[i]['tx'][0])
     require(setup[:3]==bytes.fromhex('42071d') and all(setup[k]!=29 for k in range(7,len(setup),5)),'mode write')
     expected=int.from_bytes(setup[3:7],'big')
     require(expected>>2==0x01004000,'mode bits')
     require([row['tx'] for row in rows if row.get('packet')==0 and 'tx'in row][-1]==setup.hex(),'setup drift')
    log(expected_register=expected)
    exchange(fd,0,29,b'R'+bytes([29]),expected.to_bytes(4,'big'))
    exchange(fd,0,118,b'v',bytes.fromhex('d22e2737'))
    exchange(fd,0,101,b'e',epoch.to_bytes(4,'big'))
    exchange(fd,0,86,b'V',bytes.fromhex('48340501'))
    start=exchange(fd,0,77,b'M')
    if initial:decode(start,epoch,0)
    else:require(start.hex()==prior['snapshot'],'reconnect mismatch')
    log(ready_observed_ns=now(),since_anchor_ns=now()-stamp)
    exchange(fd,0,78,b'M',start)
    if initial:
     for addr,value in [(28,0xff0200),(1,0),(2,0)]:
      exchange(fd,0,addr,bytes([82,addr]),value.to_bytes(4,'big'))
    exchange(fd,0,81,bytes.fromhex('510400011011'),bytes([6])+bytes(64) if initial else bytes.fromhex(prior['grid']))
    ids=list(range(32))+list(range(1000))+list(range(1024,1044))*30 if kind=='replay' else (list(range(12)) if tag=='powered1' else [0])
    for j,i in enumerate(ids,1):
     seq+=1;c=cases[i]
     log(sample=j,fixture=i,seq=seq,epoch=epoch)
     begin=now()
     for p,(a,b) in enumerate(zip(c['tx'],c['rx'],strict=True)):
      exchange(fd,j,p,bytes.fromhex(a),bytes.fromhex(b))
     end=now()
     buf=exchange(fd,j,6,b'M')
     a,b=decode(buf,epoch,seq,ref[i])
     require(last<a<=b,'tick order')
     last=b
     if j in [1,len(ids)]:exchange(fd,j,7,b'M',buf)
     log(sample=j,begin=begin,validated=end,complete=now(),cycles=b-a,ok=True)
     if j%100==0:print(tag,j,flush=True)
    require(not select.select([fd],[],[],.01)[0],'trailing bytes')
   log(passed=len(ids),epoch=epoch,seq=seq,last=b,snapshot=buf.hex(),grid=c['rx'][-1])
   print(tag,epoch,seq,'passed',len(ids),flush=True)
  except BaseException as exc:
   log(failure=str(exc));raise
if __name__=='__main__':
 kind,tag,wait,digest=sys.argv[1:]
 require(sha(bit)==digest,'candidate mismatch')
 cases=json.loads(P('/home/daron/TCFP-H02/algorithms/2.json').read_text())
 ref,_=reference()
 with open('physical/owner.lock','a') as guard:
  fcntl.flock(guard,fcntl.LOCK_EX|fcntl.LOCK_NB)
  session(kind,tag,int(wait))
