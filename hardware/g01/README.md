# G01 offline reproduction

[Decision](../../research/g01/README.md) · [Profile definitions](../../research/g01/geometry.md) · [Contracts](../../research/g01/refinement.md) · [Measurement boundary](../../research/g01/method.md)

Run from the repository root on Linux with assertions enabled. The scripts only need files and local development tools. No board connection. Use a new scratch tree per campaign. Scripts refuse an existing build directory. Historical evidence is never a target for regeneration.

## Review without implementation tools

Python 3.14.4 and NumPy 2.3.5 on the qualification host. Graph generation itself needs only the standard library. The offline reader verifies both archived XPE and human reports, compares window arithmetic and regenerates the pairing table. Full rate checks require the larger external traces below.

~~~bash
set -euo pipefail
export PYTHONDONTWRITEBYTECODE=1
unset PYTHONOPTIMIZE
a=hardware/g01
p=research/g01
sha256sum --quiet -c manifests/g01.sha256
python3 "$a/offline.py" "$p"
b=$(mktemp -d)
python3 "$a/metrics.py" "$b/graphs"
for f in metrics.csv catalog.csv hierarchy.json orientations.csv; do
  cmp "$b/graphs/$f" "$p/$f"
done
python3 "$a/generate.py" "$b/example" 7 H8 N
(cd "$b/example"; sha256sum --quiet -c source.sha256)
~~~

For an individual live session, compile core.sv and live.sv with the profile directory on the include path. Set top g01_live. Use FIX only for early stop. To replay, extract the matching work and profile archives together into a new directory and use the included bench.

~~~bash
mkdir "$b/test"
for t in profiles work; do tar -xzf "$p/$t.tar.gz" -C "$b/test"; done
(cd "$b/test/profiles/NH87"
 sha256sum --quiet -c source.sha256
 iverilog -g2012 -I. -s tb -o event/sim core.sv live.sv test.sv
 timeout 600 vvp event/sim +data=event/live7 >event/check
 cmp event/rtl.log event/check)
~~~

## Workstation controls and digital rebuild

Use the frozen local archives in the parent [P04 guide](../p04/README.md), the pinned Lean and Mathlib caches from R01, OSS CAD Suite, Icarus, g++ and GNU time. Native code assumes x86-64 AVX2 and available logical CPU 12. Physical commands in old bring-up documents are outside this procedure. The history driver checks sealed revisions in separate Git exports. The local P04 worktree must remain at its own anchor for the original external verification. The source export for the digital run needs no Git metadata.

~~~bash
export PATH="$HOME/.cache/ner06/lean-4.19.0-linux/bin:/usr/bin:$HOME/oss-cad-suite/bin:$PATH"
ulimit -c 0
ulimit -v 25165824
d=$(mktemp -d "$HOME/.cache/g01.XXXXXXXX")
export TMPDIR="$d"
bash "$a/protect.sh" >"$d/protection"
bash hardware/p04/history.sh >"$d/history" 2>&1
mkdir "$d/src" "$d/run"
git archive HEAD | tar -x -C "$d/src"
b=$d/run
(cd "$d/src"; bash hardware/g01/verify.sh "$b")
~~~

The primary source sizes, all static masks, development and held-out windows, 8-square screen, mutation witnesses, pinned P03 build and digital qualification run in verify.sh. Full mixed transactions use P03 shell.sv. Only P03 live Boolean behavior is carried into the experimental cores. The original receipts used the commands separately. File names inside the evidence package record pilot and final attempts.

## Routed and trace-qualified rebuild

Vivado 2025.2 at /opt/2025.2/Vivado, build 6299465. Run one implementation or power job at a time. Use two threads, 24 GiB address limit per process and retain 10 GiB free. Plan for several GiB of temporary output, particularly the source exports and XSim files. Check disk, available memory and active jobs before starting. Actual device names and constraints are in route.tcl. There is no parameter for increasing a clock when a candidate misses its target.

~~~bash
cd "$d/src"
keys=(NS47 NH67 NS87 NH87 ES47 NS42 NH62 NS82 NH82 ES42)
bash "$a/route.sh" "$b" ES42 ES47 NS47 NH67 NS87 NH87 NS42 NH62 NS82 NH82
python3 "$a/physical.py" "$b" "$b/tables"
test "$(grep -c ',MET,' "$b/tables/routes.csv")" = 20
bash "$a/links.sh" "$b"
python3 "$a/path_summary.py" "$b" "$b/tables"
for k in "${keys[@]}"; do
  bash "$a/trace.sh" "$b" "$k"
  python3 "$a/pin_audit.py" "$b" "$k"
  bash "$a/power.sh" "$b" "$k"
done
python3 "$a/pin_audit.py" "$b" "${keys[@]}"
python3 "$a/switching.py" "$b" "${keys[@]}"
python3 "$a/energy.py" "$b" "$b/tables" "${keys[@]}"
python3 "$a/annotation.py" "$b"
python3 "$a/parts.py" "$b" "$b/tables" "$b/tables"
python3 "$a/decision.py" "$b/tables"
python3 "$a/screen_check.py" "$b/tables"
python3 "$a/pace.py" "$b"
cp research/g01/metrics.csv "$b/pace/tables/pace.csv" "$b/tables/"
python3 "$a/charts.py" "$b/tables"
bash "$a/paper.sh" "$b"
cmp "$b/typeset1/TR-019.pdf" docs/pdf/TR-019.pdf
(cd "$b/typeset1";sha256sum --quiet -c "$OLDPWD/research/g01/document.sha256")
~~~

The last power sub-study, pace.py, uses the eight native side-seven checkpoints and a separate scratch subdirectory. Its 24 fixed-horizon cyclic traces are an additional sensitivity test and cannot change the frozen W1 selection. It reuses the validated P04 jobs with one request every 20 clocks. Pass audit as a second argument to recheck those files without running Vivado.

## Full raw activity replay without Vivado

The original run at ~/.cache/tcfp-g01 retains checkpoints, post-route models, SDF, raw and normalized SAIF, switching and import diagnostics. From the repository root use the inventory check alone for byte integrity. The optional second command independently replays the checks on private copies. It uses the committed archives plus only the objects in external.sha256. Keep over 13 GiB free on the temporary filesystem to leave a 10 GiB reserve.

~~~bash
orig=$HOME/.cache/tcfp-g01
(cd "$orig";sha256sum --quiet -c "$OLDPWD/research/g01/external.sha256")
TMPDIR="$orig" python3 hardware/g01/external.py research/g01 "$orig"
~~~

The reader regenerates the adapted P04 validation scripts, checks simulated PUT and GOT records, invokes the identifier normalizer and verifies all original and regenerated index hashes. It then rechecks routed data, telemetry, bit counts, hierarchy and time controls, switching rates, energy windows, matched pairs and the fresh repeat. It never writes into the source archives. No new implementation, simulation or power model is invoked.

The qualification archive preserves original pilot diagnostics. archive.py packages that specific scratch layout. It is unnecessary to rebuild or overwrite an archive to run the audits. For independent implementation replay use a second empty digital run, repeat the route, trace and power blocks for NS47 NH67 NS87 NH87 and call repeat.py with the two run roots followed by those keys. Compare graph identities, transcripts, timings and numerical report fields. Expect timestamps, checkpoint containers, raw SAIF headers, runtime and CPU observations to vary. No independent seed distribution is inferred from deterministic repetitions.
