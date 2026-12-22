import runner as r
import os,time,sys,json,threading,select,fcntl,termios,datetime
from pathlib import Path as P
tag=sys.argv[1]
assert tag in ('cold','powered','warm','reopen','listen','returned')
r.bit=P.home()/'TCFP-H04/R2'/r.bit
r.digest='fc85b4411960cf5fb216b9d22ce06f37e7a456aa09cc02fcc904181bbf2c8ceb'
assert r.sha(r.bit)==r.digest
base=P('startup')/tag
lock=open('physical/lock','a')
fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
out=base.with_suffix('.jsonl').open('x')
raw=base.with_suffix('.bin').open('xb')
r.out=out
log=r.log
now=r.now
def mark(stage,**kw):log(stage=stage,ns=now(),**kw)
def listen(seconds,until=None):
 limit=now()+int(seconds*1e9)
 while now()<limit:
  if until and until():return
  start=now()
  if select.select([fd],[],[],min(.05,max(0,(limit-start)/1e9)))[0]:
   b=os.read(fd,4096)
   end=now()
   log(read=start,end=end,offset=raw.tell(),rx=b.hex())
   raw.write(b);raw.flush()
   if not b or raw.tell()>65536:raise RuntimeError('disconnect or overflow')
  else:log(poll=start,end=now(),timeout=True)
 if until:raise TimeoutError('operator or programming deadline')
def program():
 try:r.configure()
 except BaseException as e:errors.append(str(e))
errors=[]
mark('identity',image=r.digest,port=r.port,tool=r.sha(__file__))
try:
 r.identity()
 mark('open',device=os.stat(r.port).st_rdev)
 with r.uart() as fd:
  modem=int.from_bytes(fcntl.ioctl(fd,termios.TIOCMGET,bytes(4)),sys.byteorder)
  mark('passive',baud=115200,mode='8N1 no flow',modem=modem,dtr=bool(modem&termios.TIOCM_DTR),rts=bool(modem&termios.TIOCM_RTS))
  if tag in ('cold','warm'):
   listen(.25)
   mark('await-owner')
   listen(180,lambda:base.with_suffix('.confirmed').exists())
   mark('confirmed')
  if tag in ('cold','powered','returned'):
   listen(.25)
   mark('W3')
   t=threading.Thread(target=program);t.start()
   listen(145,lambda:not t.is_alive());t.join()
   if errors:raise RuntimeError(errors)
   mark('W4')
  listen(.1 if tag=='powered' else .25)
  mark('passive-end',count=raw.tell())
  if raw.tell() or tag=='listen':mark('no-request')
  else:
   for p,v in [(29,'04010000'),(118,'d22e2737'),(101,'00000002' if tag=='warm' else '00000001'),(86,'48340501')]:
    r.exchange(fd,0,p,b'R\x1d' if p==29 else bytes([p]),bytes.fromhex(v))
   m=r.exchange(fd,0,77,b'M')
   r.decode(m,2 if tag=='warm' else 1,0)
   r.exchange(fd,0,78,b'M',m)
   mark('calibrated')
except BaseException as e:mark('error',error=str(e));raise
finally:mark('closed');raw.close();out.close()
