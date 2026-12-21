source tools/reproduce/env.sh
d=$(cat "$W/current")
for n in 06 05;do
 (cd "$d/$n"
 { if [[ $n = 06 ]];then echo 'import Bounds'; echo 'import Execute';else echo 'import TCFPFormal';fi
 cat "$R/tools/documentation/Extract.lean"; } > Extract.lean
 lake env lean Extract.lean
 python3 - "$R/formal/registry/env$n.json" <<'PY'
import sys,json
data=sorted(json.load(open('environment.json')),key=lambda x:x['name'])
print(len(data))
json.dump(data,open(sys.argv[1],'w'),ensure_ascii=False,sort_keys=True,indent=1)
PY
 )
done
