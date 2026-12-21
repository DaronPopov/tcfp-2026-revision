"""Replay individual tests that do not require input files."""
from bench import *
if not sys.argv[1].isalnum():sys.exit('Choose a fresh alphanumeric run name')
w=ROOT/'build'/sys.argv[1]
prep(w)
for t in sys.argv[2:]:
 if t not in ('limits','serial','alternate','commands','host','rollover','qos','edges'):sys.exit('Use qualify.py for generated stimuli')
 print(t,bench(w,t)[-240:],flush=True)
