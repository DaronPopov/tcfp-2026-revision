set -euo pipefail
b=$1 d=$2
u=hardware/p04
mkdir -p "$b/main" "$b/raw"
python3 hardware/p03/oracle.py "$b/raw"
grep '  live' research/p03/inputs.sha256 | (cd "$b/raw";sha256sum -c -)
for alg in event early;do
 tag=${alg}7net
 /usr/bin/time -v -o "$b/main/$tag.usage" timeout 600 bash "$u/sim.sh" "$b/main/$tag" "$d/${alg}7" 7 "$alg" net short "$b/raw"
done
PREFIX=double bash "$u/run.sh" "$b" "$d" event7net
bash "$u/run.sh" "$b" "$d" early7net
python3 "$u/report.py" "$b" event7net early7net > "$b/replay.csv"
python3 "$u/audit.py" "$b" event7net early7net > "$b/check.csv"
