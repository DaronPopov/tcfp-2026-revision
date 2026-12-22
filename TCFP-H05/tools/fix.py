from pathlib import Path
p=Path('physical')
s=(p/'runner.py').read_text()
s=s.replace("if previous:\n",'''if previous and previous[-1].stem=='reopen1':
  assert tag=='corrected1' and previous[-2].stem=='powered2'
  fail=list(map(json.loads,previous[-1].open()))
  require([x['tx'] for x in fail if 'tx'in x]==['521d'] and [x['rx'] for x in fail if 'rx'in x]==['04010003'] and 'failure' in fail[-1],'failed attempt changed')
  previous.pop()
 if previous:
''')
s=s.replace("exchange(fd,0,29,b'R'+bytes([29]),bytes.fromhex('04010000'))","""expected=0x04010000
    if not initial:
     rows=list(map(json.loads,previous[-1].open()))
     i=[row['fixture'] for row in rows if 'fixture'in row][-1]
     setup=bytes.fromhex(cases[i]['tx'][0])
     require(setup[:3]==bytes.fromhex('42071d') and all(setup[k]!=29 for k in range(7,len(setup),5)),'mode write')
     expected=int.from_bytes(setup[3:7],'big')
     require(expected>>2==0x01004000,'mode bits')
     require([row['tx'] for row in rows if row.get('packet')==0 and 'tx'in row][-1]==setup.hex(),'setup drift')
    log(expected_register=expected)
    exchange(fd,0,29,b'R'+bytes([29]),expected.to_bytes(4,'big'))""")
(p/'corrected.py').write_text(s)
