import threading,select,os,fcntl,termios,time
from pathlib import Path
now=time.monotonic_ns
def eligible(start,end,arrivals):
 return all(start<=t<=end for t in arrivals)
def establish(fd,tag,kind,delay,log,configure):
 modem=int.from_bytes(fcntl.ioctl(fd,termios.TIOCMGET,bytes(4)),'little')
 log(passive_ns=now(),modem=modem,dtr=bool(modem&termios.TIOCM_DTR),rts=bool(modem&termios.TIOCM_RTS),mode='8N1 no flow')
 arrivals=[]
 def collect(ms,until=None):
  deadline=now()+ms*1000000
  while now()<deadline:
   if until and until():return
   t=now()
   if select.select([fd],[],[],max(0,min(.025,(deadline-t)/1e9)))[0]:
    b=os.read(fd,4096)
    stamp=now();arrivals.append(stamp)
    log(read=t,end=stamp,offset=f.tell(),passive=b.hex())
    f.write(b);f.flush()
    if not b or f.tell()>524288:raise RuntimeError('disconnect or capture limit')
   else:log(poll=t,end=now(),timeout=True)
  if until and not until():raise TimeoutError('passive deadline')
 with open('physical/raw/'+tag+'.bin','xb') as f:
  anchor=now()
  collect(200)
  if kind=='warm':
   flag=Path('physical/'+tag+'.confirmed')
   if flag.exists():raise RuntimeError('old marker')
   log(awaiting_reset=now())
   collect(180000,flag.exists)
   anchor=now()
  if arrivals:raise RuntimeError('unexpected preflight input')
  start=end=0
  if kind in ('powered','cold'):
   result=[]
   def work():
    try:result.append(configure())
    except BaseException as e:log(config_error=str(e))
   worker=threading.Thread(target=work)
   worker.start()
   try:collect(145000,lambda:not worker.is_alive())
   finally:worker.join()
   anchor,start=result[0];end=anchor
  collect(100+delay)
  log(boundary=now(),start_load=start or None,return_load=end or None,bytes_seen=f.tell(),legacy_clean=not arrivals)
  if not eligible(start,end,arrivals):raise RuntimeError('outside configuration')
  return anchor
