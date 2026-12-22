# P03 · offline reproduction

[Design](../../research/p03/contract.md) · [Results](../../research/p03/README.md) · [Qualification](../../research/p03/gates.md). Use the existing Linux toolchain from the repository root. Do not use any board connection. Use separate writable disk scratch for each run and leave at least 10 GiB reserve. The original tmpfs quota did not accommodate a second export.

## Example and full verification

```bash
set -euo pipefail
export PYTHONDONTWRITEBYTECODE=1
unset PYTHONOPTIMIZE
mkdir -p "$HOME/.cache/tcfp-p03/tmp"
export TMPDIR="$HOME/.cache/tcfp-p03/tmp"
a=hardware/p03
r=research/p03
d=$(mktemp -d)
python3 "$a/oracle.py" "$d"
bash "$a/sim.sh" "$d" 2 event
head -5 "$d/event2.log"
```

T columns are record index, inclusive busy clocks, evaluated sites, phase changes outside clearing, metadata opportunities, potential directed deliveries, peak simultaneous evaluations and extra held cycles. The first live record initializes. Drive reset and init again to cancel a session. No persisted firmware or recovery image.

```bash
bash "$r/history.sh"
timeout 420 bash hardware/p02/verify.sh >"$d/p02.log"
bash "$a/verify.sh" "$d/full"
d=$d/full
for mode in event sweep early;do bash "$a/sim.sh" "$d" 8 "$mode";done
python3 "$a/analyze.py" "$d"
cmp "$r/streams.csv" "$d/streams.csv"
for f in arrivals activity;do gzip -dc "$r/$f.csv.gz" |cmp - "$d/$f.csv";done
grep -v ' binary.log$' "$r/inputs.sha256" | (cd "$d";sha256sum --quiet -c -)
timeout 300 bash formal/p03/collision.sh >"$d/collision"
timeout 300 bash formal/p03/cover.sh >"$d/covers"
python3 "$a/cover.py" "$d/covers"
bash formal/p03/paper.sh
sha256sum --quiet -c manifests/p03.sha256 research/p03/closure.sha256
python3 research/retention/links.py
```

The binary bench receipt is printed to verify.sh stdout. To recreate its separate hash run vvp "$d/binary" +data="$d/v7" into binary.log. The witness generator constrains two frames only. Legal choices elsewhere can change model displays. The scripts require existing pinned caches and archive paths documented in [P02](../p02/README.md). The controls use the original CPU affinity. The live CPU harness requires AVX2 and Linux logical CPU 12. Native timings vary. A second build in a fresh directory runs the same cpu.sh on regenerated live files. Run measure.py against a scratch parent with native1–3.csv and second-build v/native1–3.csv. For exact stored chart replay use the archived timings.

```bash
chart=$(mktemp -d)
cp "$d/streams.csv" "$chart/"
(
for i in 1 2 3;do
 mkdir -p "$chart/v"
 gzip -dc "$r/native$i.csv.gz" >"$chart/native$i.csv"
 gzip -dc "$r/freshnative$i.csv.gz" >"$chart/v/native$i.csv"
done
cp "$r/timing.csv" "$chart/"
python3 "$a/measure.py" "$chart"
for f in native costs;do cmp "$r/$f.csv" "$chart/$f.csv";done
for f in costs crossover;do python3 "$a/charts.py" "$chart" "$f" | cmp - "$r/$f.svg";done
)
```

Use a separate scratch copy of these records for stored-chart replay to preserve newly measured data.

## Implementation and netlists

Run sequentially with Vivado 2025.2. No hardware manager commands. Each new implementation output directory must not exist. The experiment used one build per profile and repeated event7 from an isolated export of 0552e57. F0 is generated directly from the pinned P02 code. The alternate reopens that checkpoint at a slower period.

```bash
mkdir "$d/F" "$d/f0"
python3 hardware/p02/fixed.py "$d/F"
(cd "$d/f0";ulimit -v 25165824
 /usr/bin/time -v -o usage timeout 900 /opt/2025.2/Vivado/bin/vivado -mode batch -source "$d/F/route.tcl" -tclargs 7 FIXED 11.765 >console 2>&1)
bash "$a/fallback.sh" "$d/f0" "$d/f020"
for b in event2 sweep2 event7 sweep7 binary7 early7;do
 n=${b: -1}; p=11.765
 if [ "$n" = 2 ];then p=20;fi
 bash "$a/route.sh" "$d/$b" "$n" "${b%?}" "$p"
done
mkdir "$d/isolated"
git archive 0552e57 hardware/p03 | tar -x -C "$d/isolated"
(cd "$d/isolated"; bash hardware/p03/route.sh "$d/repeat7" 7 event 11.765)
builds=(f0 f020 event2 sweep2 event7 sweep7 binary7 early7 repeat7)
python3 "$a/timing.py" "$d" "${builds[@]}"
tests=(event2:net event7:net sweep2:net sweep7:net early7:net binary7:net event2:timed event7:timed event2:synth event7:synth)
for spec in "${tests[@]}";do
 b=${spec%:*}; k=${spec#*:}
 /usr/bin/time -v -o "$d/$b/$k-use" timeout 420 bash "$a/net.sh" "$d/$b" "${b: -1}" "$k" "$d" "${b%?}" >"$d/$b/$k.out" 2>&1
done
python3 "$a/net_audit.py" "$d" "${tests[@]}"
```

Inspect warnings and timing coverage in addition to script checks. Never reuse edited constraints on an older report. The export.py command with scratch parent and build names regenerates a compact evidence tree using the pinned P02 collector. Run only in a disposable export. It writes into research/p03. Full reports and DCPs are external scratch. Hashes include paths and timestamps and are receipts for the original runs only.
