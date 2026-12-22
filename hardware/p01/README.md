# P01-A v1 · experimental synchronous core

[Protocol](../../research/p01/contract.md) · [Evidence](../../research/p01/README.md) · [Verification](../../research/p01/gates.md)

Two SystemVerilog sources only, tile.sv and core.sv. No legacy ISA, wrapper, packet decoder, external reset circuit, asynchronous pins or deployment path. Both profiles are unintegrated out-of-context designs. No bitstream. Do not select them in legacy builds.

## Offline recipe

Start at the root of a fresh Git export or checkout with the [existing caches](../../REPRODUCE.md). Commands here use Bash on Linux. Use an empty scratch directory. Source and evidence remain separate.

```bash
set -eo pipefail
a=hardware/p01
r=research/p01
export PYTHONDONTWRITEBYTECODE=1
d=$(mktemp -d)
python3 "$a/model.py" "$d"
iverilog -g2012 -s tb -Ptb.N=2 -o "$d/s" "$a"/{tile,core,test}.sv
vvp "$d/s" +data="$d/v2" >"$d/smoke"
tail -3 "$d/smoke"
bash "$a/verify.sh" | tee "$d/recheck"
b=$(head -1 "$d/recheck")
python3 "$a/summary.py" "$b/B" >"$d/chart.svg"
cmp "$d/chart.svg" "$r/chart.svg"
for n in 2 7; do
  bash "$a/route.sh" "$d/b$n" "$n"
  bash "$a/internal.sh" "$d/b$n"
  (ulimit -v 25165824; timeout 240 bash "$a/xsim.sh" "$d/b$n" "$n" "$d" >"$d/x$n")
  diff <(grep '^P ' "$d/b$n/xsim.log") <(grep '^P ' "$r/log$n")
done
bash formal/p01/paper.sh
sha256sum --quiet -c manifests/p01.sha256
python3 research/retention/links.py
```

summary.py also regenerates regimes.csv and tradeoffs.svg. For the legacy CPU trials use the unchanged algorithms/spatial/dynamic/verify.sh in an A08 export. The directory printed on its first line contains raw CSVs. Compare timings statistically. For historic seals execute research/dynamic/history.sh from the full repository and verify manifests/dynamic.sha256 and manifests/spatial.sha256 inside a clean A08 export. The generated net.v and routed.dcp hashes describe the archived run, with no expectation of byte-identical Vivado reimplementation. The secondary Icarus net.sh uses xeclib and the same arguments as xsim.sh. See initial-failures.md before interpreting other primitive libraries.

## Transaction example

With a synchronous peer, assert rst through a rising edge, deassert, then issue init_req=1, mode=0, query=0. Hold valid until ready on an edge. Wait for response with configured and no error, sample epoch=0 and acknowledge with take. To drive a source at site zero present init_req=0, query=0, expected=0, sel=1, flags=1 and values=0x7fffffff. Hold until accepted. For side two wait for ticks=4 **at response**, read phases in row-major order [MAX,MAX,MAX,0] and acknowledge. Never poll ticks as a completion signal. On lost correlation discard the entire session, reset synchronously, initialize and reconstruct sources from the last authoritative transaction history. No hardware recovery command is part of this example.

The testbench runs this example and the complete fixture via public pins. test.sv logs transaction index, metadata tile-edges, data notifications, peak pending, inclusive clocks and deliberate extra response stalls. Programmatic status is the response, error, configured, cleared, epoch and ticks bundle. Metadata, pending and move are observation pins for audit, sampled before the corresponding rising edge. No persistent performance RAM. No transition counters change in an idle core.
