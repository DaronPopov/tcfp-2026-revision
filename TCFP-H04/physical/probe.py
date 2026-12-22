import runner as r
with open('physical/owner.lock','a') as guard:
 r.fcntl.flock(guard,r.fcntl.LOCK_EX|r.fcntl.LOCK_NB)
 r.identity()
 with open('physical/diagnostic.jsonl','x') as f:
  r.out=f
  r.log(attempt='delayed readiness',port=r.port,image=r.sha(r.bit),ns=r.now())
  try:
   with r.uart() as fd:
    r.exchange(fd,0,29,b'R\x1d',bytes.fromhex('04010000'))
    for j in range(2):
     try:r.exchange(fd,j,86,b'V',bytes.fromhex('48340401'))
     except RuntimeError as e:
      if str(e)!='length or value mismatch' or r.json.loads(r.P(f.name).read_text().splitlines()[-1]).get('rx')!='48340400':raise
      r.log(not_ready=True)
    r.require(not r.select.select([fd],[],[],.01)[0],'trailer')
   r.log(diagnostic='complete')
  except BaseException as e:r.log(failure=str(e));raise
