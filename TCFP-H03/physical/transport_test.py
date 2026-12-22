"""Model-only transport tests. The runner is imported without its entry point."""
import io,os,pty,tty,threading
import runner
runner.out=io.StringIO()
def check(reply,expected):
 a,b=pty.openpty()
 tty.setraw(b)
 def respond():
  assert os.read(a,128)==b'M'
  os.write(a,reply)
 t=threading.Thread(target=respond)
 t.start()
 try:
  assert runner.exchange(b,0,77,b'M',b'\x00'*96)==reply
  ok=True
 except RuntimeError:ok=False
 finally:
  t.join(2);os.close(a);os.close(b)
 assert ok==expected
check(bytes(96),True)
check(bytes(95),False)
check(bytes(97),False)
check(bytes(95)+b'a',False)
print('PASS isolated PTY exact, truncation, duplicate tail and value mismatch')
