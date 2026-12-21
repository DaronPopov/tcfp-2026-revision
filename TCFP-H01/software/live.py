"""Linux only. One authorized action per process, no auto-selection or retries."""
import array,datetime,fcntl,hashlib,json,os,select,statistics,subprocess,sys,termios,time
from pathlib import Path
from contextlib import contextmanager
P=Path
serial='210183BEA297'
port='/dev/serial/by-id/usb-Digilent_Digilent_USB_Device_'+serial+'-if01-port0'
bit=P('hardware/targets/basys3/bitstreams/H01-2X2.bit')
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
def exchange(fd,idx,packet,tx,expected):
 if select.select([fd],[],[],0.002)[0]:
  log(unexpected=os.read(fd,1024).hex());raise RuntimeError('unexpected bytes')
 log(case=idx,packet=packet,tx=tx.hex(),expected=expected.hex())
 start=time.monotonic_ns()
 require(os.write(fd,tx)==len(tx),'partial write')
 buf=b''
 while len(buf)<len(expected):
  left=0.65-(time.monotonic_ns()-start)/1e9
  if left<=0 or not select.select([fd],[],[],left)[0]:break
  chunk=os.read(fd,1024)
  if not chunk:break
  buf+=chunk
 elapsed=time.monotonic_ns()-start
 log(case=idx,packet=packet,rx=buf.hex(),ns=elapsed,sha=hashlib.sha256(buf).hexdigest(),match=buf==expected)
 require(buf==expected,f'reply mismatch at {idx}/{packet}: {buf.hex()}')
 if tx[:1]==b'Q':
  log(case=idx,packet=packet,lanes=[int.from_bytes(buf[i:i+4],'big',signed=True) for i in range(1,len(buf),4)])
 return elapsed
def run(fd,limit):
 for addr,value in [(29,0x04010000),(28,0xff0200),(1,0),(2,0)]:
  exchange(fd,-1,addr,bytes([82,addr]),value.to_bytes(4,'big'))
 exchange(fd,-1,81,bytes.fromhex('510400011011'),b'\x06'+bytes(64))
 print('Boot and zero-state checks passed',flush=True)
 times=[]
 for case in cases[:limit]:
  j=case['id']
  log(case=j,name=case['name'],initial=case['init'],expected_final=case['steps'][-1][1:])
  t=time.monotonic_ns()
  for p,(a,b) in enumerate(zip(case['tx'],case['rx'],strict=True)):
   exchange(fd,j,p,bytes.fromhex(a),bytes.fromhex(b))
  times.append((time.monotonic_ns()-t)/1e6)
  log(case=j,host_ms=times[-1])
  if j in [0,11,99,999]:print('Completed',j+1,flush=True)
 if select.select([fd],[],[],.01)[0]:
  log(trailing=os.read(fd,1024).hex());raise RuntimeError('trailing data')
 log(passed=limit,minimum=min(times),median=statistics.median(times),maximum=max(times))
def main(action,digest):
 global out,cases
 require(action in ['configure','test12','test100','test1000'],'invalid action')
 require(sha(bit)==digest,'bitstream identity')
 cases=json.loads(P('algorithms/2.json').read_text())
 require(sha('algorithms/2.json')==P('manifests/approved-vectors').read_text().strip(),'corpus drift')
 with open('verification/physical/owner.lock','a') as lock:
  fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
  identity()
  name=P('verification/physical')/(str(time.time_ns())+'-'+action+'.jsonl')
  with name.open('x') as out:
   print(name,flush=True)
   log(action=action,device=serial,port=port,profile='H01-2X2',bitstream=digest,clock=50000000,baud=115200,host=os.uname().nodename,python=sys.version,seed=601)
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
