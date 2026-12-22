set -euo pipefail
b=$1
p=$2
mkdir -p "$p"
u=hardware/p04
main=(event2net early2net event7net early7net event2timed early2timed event7timed early7timed sweep7net)
python3 "$u/report.py" "$b" "${main[@]}" event7repeat early7repeat event7rtl early7rtl event2rtl early2rtl > "$p/windows.csv"
python3 "$u/audit.py" "$b" "${main[@]}" > "$p/coverage.csv"
python3 "$u/paired.py" "$p"
python3 - "$p" <<'PY'
from pathlib import Path
import csv,sys
d=Path(sys.argv[1])
def rows(name):return list(csv.DictReader(open(d/(name+'.csv'))))
w=rows('windows')
assert len(w)==222,len(w)
assert len(rows('regimes'))==24
m=rows('coverage')
assert len(m)==189 and all(int(r['agree']) and not int(r['differing']) and not int(r['mapped_xz']) for r in m)
for a in ('event','early'):
 for seed in (311,313,317):
  q=[r for r in w if r['tag'] in [a+'7net',a+'7repeat'] and r['window']==f'leaf{seed}_run']
  assert len(q)==2 and q[0]|{'tag':q[1]['tag']}==q[1]
print('Verified paired power records and direct switching controls')
PY
