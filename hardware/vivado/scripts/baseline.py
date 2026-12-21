"""Reproduce NER-01 using its own unchanged shell runners in a fresh export."""
import io,subprocess as sp,sys,tarfile,shutil
from pathlib import Path
root=Path(__file__).resolve().parents[1]
if not shutil.which('bash'):sys.exit('BLOCKED original runner needs Bash')
sp.run([sys.executable,root/'scripts/verify.py'],check=True)
dst=root/'build'/sys.argv[1]
if not sys.argv[1].isalnum():sys.exit('Use a fresh alphanumeric run name')
dst.mkdir(parents=True)
data=sp.check_output(['git','-C',root.parent/'NER-01','archive','b0ad6960632a20ecd70643bafe977c501dd10574'])
with tarfile.open(fileobj=io.BytesIO(data)) as f:f.extractall(dst,filter='data')
result=sp.run(['bash','scripts/all.sh','../../../archive','rerun'],cwd=dst,timeout=900)
if (dst/'rerun/qualify/errors.csv').read_bytes()!=(root/'qualification/counterexamples/ner01.csv').read_bytes():sys.exit('Baseline mismatch')
print('Baseline error list matches, original regression exit',result.returncode)
sys.exit(result.returncode)
