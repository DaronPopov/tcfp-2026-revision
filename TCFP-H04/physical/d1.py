"""Single authorized D1 load and read-only observation. No compute command."""
import runner as r
from pathlib import Path
def word(fd,p):
 a=bytes([p])
 r.require(p in (0x76,0x65,0x56),'unsupported probe')
 r.require(not r.select.select([fd],[],[],.002)[0],'unexpected input')
 t=r.now()
 r.log(sample=0,packet=p,tx=a.hex(),prepared=t)
 r.require(r.os.write(fd,a)==1,'short write')
 raw=b''
 while len(raw)<4:
  left=.65-(r.now()-t)/1e9
  if left<=0 or not r.select.select([fd],[],[],left)[0]:break
  got=r.os.read(fd,1024)
  if not got:break
  raw+=got
 r.log(sample=0,packet=p,rx=raw.hex(),start=t,end=r.now())
 r.require(len(raw)==4,'diagnostic length')
 return int.from_bytes(raw,'big')
def inspect(fd):
 r.exchange(fd,0,29,b'R\x1d',bytes.fromhex('04010000'))
 s=word(fd,0x76)
 r.require(s>>24==0xd1 and not s&0x00c0c000,'bad header')
 epoch=word(fd,0x65)
 v=word(fd,0x56)
 r.require(v in (0x48340400,0x48340401),'V')
 r.log(status=s,epoch=epoch,delay=s&16383,armed=s>>21&1,exhausted=s>>20&1,terminal=s>>19&1,usable=s>>18&1,nonzero=s>>17&1,reset=s>>16&1,v=v)
 r.require((v&1)==(s>>18&1) and bool(epoch)==bool(s>>17&1),'inconsistent')
 r.exchange(fd,0,118,b'v',s.to_bytes(4,'big'))
 r.require(not r.select.select([fd],[],[],.01)[0],'trailer')
if __name__=='__main__':
 r.bit=Path('diagnostics/D1/bitstreams/H04-D1.bit')
 r.digest=Path('manifest/D1-image.sha256').read_text().split()[0]
 with open('physical/owner.lock','a') as guard,open('physical/D1.jsonl','x') as r.out:
  r.fcntl.flock(guard,r.fcntl.LOCK_EX|r.fcntl.LOCK_NB)
  r.log(profile='D1',image=r.digest,port=r.port,baud=115200,ns=r.now())
  try:
   r.identity()
   r.configure()
   with r.uart() as fd:inspect(fd)
   r.log(diagnostic='complete')
  except BaseException as e:r.log(failure=str(e));raise
