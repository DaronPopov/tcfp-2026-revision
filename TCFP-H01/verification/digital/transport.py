"""Exercise exchange framing on a private PTY without opening USB."""
import os,pty,sys,tty,threading,io
sys.path.insert(0,'software')
import live
live.out=io.StringIO()
for data in [b'\x04\x01\x00\x00',b'\x04',b'\x04\x01\x00\x01',b'\x04\x01\x00\x00\x00']:
 a,b=pty.openpty();tty.setraw(b)
 def reply():
  assert os.read(a,16)==b'R\x1d'
  os.write(a,data)
 t=threading.Thread(target=reply);t.start()
 passed=True
 try:live.exchange(b,0,0,b'R\x1d',b'\x04\x01\x00\x00')
 except RuntimeError:passed=False
 t.join();os.close(a);os.close(b)
 assert passed==(data==b'\x04\x01\x00\x00')
print('PTY framing, short, altered, surplus PASS')
