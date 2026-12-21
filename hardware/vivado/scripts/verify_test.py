from pathlib import Path
import subprocess as sp
for i in (1,2):
 log=Path(f'build/replay{i}.log').read_text()
 assert log.endswith('PASS\n')
 assert Path(f'build/legacy{i}/formal.txt').read_text().count('PASS')==8
sp.run(['bash','scripts/sanitize.sh'],check=True,timeout=900)
