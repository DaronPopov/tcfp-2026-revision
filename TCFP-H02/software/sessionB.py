"""Linux only. One authorized action per process, no auto-selection or retries."""
import array,datetime,fcntl,hashlib,json,os,select,statistics,subprocess,sys,termios,time
from pathlib import Path
from contextlib import contextmanager
P=Path
serial='210183BEA297'
port='/dev/serial/by-id/usb-Digilent_Digilent_USB_Device_'+serial+'-if01-port0'
bit=P('hardware/targets/basys3-h02/bitstreams/H02-2X2.bit')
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
  os.close(fd)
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
  buf+=data
 end=now()
 log(sample=j,packet=p,rx=buf.hex(),start=start,queued=queued,first=first,end=end)
 require(len(buf)==size and (b is None or buf==b),'length or value mismatch')
 return buf
def run(fd,limit):
 ref,_=reference()
 for addr,value in [(29,0x04010000),(28,0xff0200),(1,0),(2,0)]:
  exchange(fd,0,addr,bytes([82,addr]),value.to_bytes(4,'big'))
 exchange(fd,0,81,bytes.fromhex('510400011011'),bytes([6])+bytes(64))
 reset=exchange(fd,0,77,b'M')
 epoch=int.from_bytes(reset[4:8],'big')
 decode(reset,epoch,0)
 exchange(fd,0,78,b'M',reset)
 if limit==1600:
  prior=[p for p in P('verification/physical').glob('*-test32.jsonl') if sha(p)!='4b2eaf2599d3c2fe701b515a9b47974ce8f01416aca443663c522cd0fb99dca2']
  require(len(prior)==1,'prior session')
  prev=json.loads(prior[0].read_text().splitlines()[-1])
  require(prev['passed']==32 and epoch==prev['epoch']+1,'epoch mismatch')
 ids=list(range(32)) if limit==32 else list(range(1000))+list(range(1024,1044))*30
 print('Calibration matched, epoch',epoch,flush=True)
 last=0
 for j,i in enumerate(ids,1):
  c=cases[i];log(sample=j,fixture=i,epoch=epoch)
  begin=now()
  for p,(a,b) in enumerate(zip(c['tx'],c['rx'],strict=True)):
   exchange(fd,j,p,bytes.fromhex(a),bytes.fromhex(b))
  end=now()
  buf=exchange(fd,j,6,b'M')
  a,b=decode(buf,epoch,j,ref[i])
  require(last<a<=b,'counter order')
  last=b
  if j in [1,limit]:exchange(fd,j,7,b'M',buf)
  log(sample=j,begin=begin,validated=end,complete=now(),cycles=b-a,ok=True)
  if j in [1,12,32] or j%100==0:print('passed',j,flush=True)
 if select.select([fd],[],[],.01)[0]:
  log(trailing=os.read(fd,1024).hex());raise RuntimeError('unexpected trailer')
 log(passed=len(ids),epoch=epoch)
def main(action,digest):
 global out,cases
 require(action in ['configure','test32','test1600'],'invalid action')
 require(sha(bit)==digest,'bitstream identity')
 cases=json.loads(P('algorithms/2.json').read_text())
 require(sha('algorithms/2.json')==P('manifests/approved-vectors').read_text().strip(),'corpus drift')
 with open('verification/physical/owner.lock','a') as lock:
  fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
  identity()
  name=P('verification/physical')/(str(time.time_ns())+'-'+action+'.jsonl')
  with name.open('x') as out:
   print(name,flush=True)
   log(action=action,device=serial,port=port,profile='H02-2X2',bitstream=digest,clock=50000000,baud=115200,host=os.uname().nodename,python=sys.version,seed=601)
   try:
    if action=='configure':
     def jtag(*args):
      cmd=['openFPGALoader','-c','digilent','--ftdi-serial',serial,'--freq','1000000',*args]
      log(command=cmd)
      p=subprocess.run(cmd,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,timeout=40,text=True)
      log(output=p.stdout,rc=p.returncode);print(p.stdout)
      require(p.returncode==0,'JTAG failure');return p.stdout
     txt=jtag('--detect')
     require(txt.count('idcode')==1 and '0x362d093' in txt,'unexpected chain')
     jtag('-m','-v',str(bit.resolve()))
     jtag('--read-register','STAT')
    else:
     with uart() as fd:run(fd,int(action[4:]))
   except BaseException as e:log(failure=str(e));raise
if __name__=='__main__':main(*sys.argv[1:])
