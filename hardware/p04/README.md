# Offline P04 reproduction

Run in a clean P04 source export on Linux. No serial tools or hardware connection. Keep Python assertions enabled. Use the existing P03 prerequisites, Vivado 2025.2 in /opt/2025.2, XSim and GNU time. All output roots below must be new except the immutable P03 archive. The power and trace archives are ordinary gzip tar files. Inspect with tar -tzf or unpack into a new scratch directory. No simulator is needed for the first check.

~~~bash
set -euo pipefail
export PYTHONDONTWRITEBYTECODE=1
unset PYTHONOPTIMIZE
u=hardware/p04
p=research/p04
a=hardware/p03
sha256sum --quiet -c manifests/p04.sha256
python3 "$u/offline.py" "$p"
python3 research/retention/links.py
t=$(mktemp -d)
mkdir -p "$t/research/p04"
cp "$p/windows.csv" "$t/research/p04/"
ln -s "$PWD/research/p03" "$t/research/p03"
python3 "$u/paired.py" "$t/research/p04"
python3 "$u/plots.py" "$t/research/p04"
for f in pairs.csv regimes.csv work.svg balance.svg regimes.svg;do
 cmp "$p/$f" "$t/research/p04/$f"
done
~~~

## Rebuild the matched sample

Use the original verified checkpoint directory and a fresh scratch root outside the tree. Archive access is needed for these exact hashes. Regenerating P03 with its own guide yields new timestamps and must be audited independently. Run one implementation or power process at a time. Reserve at least 10 GiB free after staging, cap processes at 24 GiB and ensure scratch stays within 12 GiB. Parent history uses isolated Git archives.

~~~bash
d=$HOME/.cache/tcfp-p03/verified
b=$(mktemp -d "$HOME/.cache/p04.XXXXXXXX")
mkdir "$b/tmp"
export TMPDIR="$b/tmp"
(cd "$d";sha256sum --quiet -c "$OLDPWD/$p/p03.sha256")
bash "$u/history.sh"
timeout 700 bash "$a/verify.sh" "$b/control"
bash "$u/fresh.sh" "$b/reproduced" "$d"
python3 - "$b/reproduced/replay.csv" "$p/windows.csv" <<'PY'
import sys
a,b=[set(open(x).read().splitlines()) for x in sys.argv[1:]]
assert len(a)==9 and a<=b
PY
~~~

The fresh sample uses seed 311 on both large profiles. It includes default, ambient, 25 °C and 60 °C, one SAIF per architecture. It was run from an independent archive of 5c5fd4f. The parent verification ran in an export of b232d23. The baseline has no P04 instrumentation.

## Full P04 campaign

~~~bash
bash "$a/route.sh" "$b/early2" 2 early 20
bash "$a/route.sh" "$b/earlyRepeat7" 7 early 11.765
python3 "$a/timing.py" "$b" early2 earlyRepeat7
grep -q FAILED "$b/timing.csv" && exit 1
mkdir "$b/main" "$b/main/raw"
ln -s "$b/early2" "$b/main/early2"
python3 "$a/oracle.py" "$b/main/raw"
grep '  live' research/p03/inputs.sha256 | (cd "$b/main/raw";sha256sum -c -)
tags=(event7net early7net event2net early2net event7timed early7timed event2timed early2timed sweep7net event7rtl early7rtl event2rtl early2rtl)
bash "$u/batch.sh" "$b/main" "$d" "${tags[@]}"
PREFIX=double bash "$u/run.sh" "$b" "$d" event7net
bash "$u/run.sh" "$b" "$d" "${tags[@]:1}" event7repeat early7repeat
bash "$u/collect.sh" "$b" "$b/results"
for f in windows.csv coverage.csv pairs.csv regimes.csv;do
 cmp "$p/$f" "$b/results/$f"
done
~~~

Check route.rpt, timing.rpt, actual.xdc, methodology, CDC and DRC before promoting rebuilt runs. Review deviations instead of modifying expected values. Run bash hardware/p04/paper.sh only in a disposable export for two independent builds. It writes docs/pdf/TR-018.pdf in that export.

## Evidence map

- [Profile audit](../../research/p04/audit.md) and [gate ledger](../../research/p04/gates.md). Help from vivado -mode batch -source hardware/p04/help.tcl in scratch using an absolute script path. Trailing spaces normalized in help.txt. Versioned raw output retained at preregistration.
- [Power](../../research/p04/power.tar.gz) contains per-tag text, XPE and console logs. Use power/doubleevent7net for the primary event7net table, power/event7net for the earlier report-only pilot. The latter used first.tcl. The wrong strip path is a negative control.
- [Traces](../../research/p04/traces.tar.gz) contains main/TAG/index.csv, cycle windows, testbench log, capture Tcl and resource receipts. Each index gives time in ps, period, result count, X/Z count and SHA256 for raw SAIF, import SAIF, accepted inputs and emitted observations. The two TB outputs are hashed as ordered Python field lists. W3 and warm exclude initialization from those lists.
- [Checks](../../research/p04/checks.tar.gz) preserves failed attempts, successful scope audit, prior suite and independent replay. pilot.tcl and probe.tcl document the initial reader issue. [Routes](../../research/p04/routes.tar.gz) holds P04 implementation reports. Archived P03 reports stay in [P03](../../research/p03/README.md).
- Original scratch under ~/.cache/tcfp-p04 uses raw/ as the oracle directory, linked at main/raw. [External hashes](../../research/p04/external.sha256) include regenerable SAIF import diagnostics, switch tables, source windows and netlists. Run sha256sum from that root. [Historical hashes](../../research/p04/p03.sha256) use the P03 archive root. Reruns have their own paths and timestamps. archive.py packages this original campaign including failed pilot directories. It is not a build dependency.
