from pathlib import Path
import fcntl,sys,os
root=Path.cwd()
old=Path.home()/'TCFP-H02'
sys.path.insert(0,str(old/'software'))
import live
from live import serial,require,subprocess,sha,now,identity,log,bit
os.chdir(old)
digest='c8f6ba7bfd98a48f399cd6c2736f629df089a62734c003c6f3e43f7295cf45f6'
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
 jtag('-m','-v',str(bit.resolve()))
 stamp=now()
 status=jtag('--read-register','STAT')
 for key,val in [('CRC Error','No CRC error'),('ID Error','No ID error'),('XADC Over temp','0x0'),('Done','0x1'),('EOS','0x1'),('GWE','0x1'),('INIT Complete','0x1')]:
  require(re.search('^'+key+r'\s+'+val+r'\s*$',status,re.M),'STAT '+key)
 return stamp
with (root/'physical/lock').open('a') as guard:
 fcntl.flock(guard,fcntl.LOCK_EX|fcntl.LOCK_NB)
 with (root/'physical/H02-load.jsonl').open('x') as live.out:
  log(profile='H02',digest=digest,device=serial)
  identity()
  configure()
