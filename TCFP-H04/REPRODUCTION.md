# Offline reproduction on the owner host

Keep all recorded directories intact. H04 uses the existing Linux host,
absolute pinned historical references, Python 3, Icarus, the OSS CAD Suite,
Vivado 2025.2 build 6299465 and systemd user scopes. No native Windows
execution has been qualified. In the delivery root, read-only checks are

```bash
sha256sum --quiet -c manifest/delivery.sha256
sha256sum --quiet -c manifest/{candidate,builds,R1,recovery}.sha256
bash tools/protect
```

For replay use a new directory. Do not copy physical logs over any original.
These steps intentionally exclude hardware commands. Ferrite's local stdio
exec launches each job. Check results/TAG.exit after every call because the
MCP response can succeed even when a subprocess exits nonzero.

```bash
set -eu
umask 077
cd ~/TCFP-H04
p=$(mktemp -d "$HOME/.cache/H04-repro.XXXXXX")
mkdir "$p"/{results,manifest}
cp -r tools formal simulation analysis profiles physical "$p/"
cp manifest/{R1,image}.sha256 "$p/manifest/"
cd "$p"
export PYTHONDONTWRITEBYTECODE=1
sed -i "s|W=\$HOME/.cache/tcfp-h04|W=$p/work|" tools/run
run_checked(){
 python3 tools/ferrite/exec.py "$1" bash tools/run "tools/$2"
 test "$(cat results/$1.exit)" = 0
}
run_checked matrix matrix
run_checked earlyR early
run_checked local local
run_checked statusR sessiontest
run_checked rreg rregress
run_checked full full
run_checked dtest diagnostic
python3 simulation/checkD.py
python3 analysis/recovery.py
python3 analysis/incident.py
cmp results/full.trace ~/TCFP-H04/results/full.trace
```

The original source list points to protected local dependencies, including
the H04-R delivery itself. Use it unchanged. The temporary copy of tools/run
selects separate build outputs. To reroute after checks, remove nothing.
Use run_checked fit implementR in the new directory, then point a disposable
copy of tools/checkroute.py at the new work/R1. D1 uses fitD and checkD.py
after diagnostic. Check actual reports manually and retain the new build
identity. No rebuilt file inherits programming authorization. For simulation
of only the routed R timer use run_checked timerNet net and run_checked
post conetest after fit. Isolated ports assume p_0_in is released reset.
No complete timing simulation. The delivered reports were derived with
analysis/resources.py against historical and new build directories.

analysis/audit.py is a strict acceptance check for the original R series.
It produces a failed startup row and must return nonzero for the retained
first fault. Run in scratch only. No empty program tables represent passes.
The full trace reference comparison in tools/review changes the metadata
tag only. tools/review and tools/seal.py create immutable records once.
Do not repeat them in a recorded delivery.

## R2 and D1 follow-up

Keep D1 and R2 separate. In the first scratch procedure, run diagnostic to
stage D1 before using inject. Place the R2 copy beside that diagnostics
directory (scratch/R2). Preserve the original H04-R2 absolute inputs or
verify every rewritten source list entry against R2/manifest/R1.sha256 by
content. Change only the scratch R2/tools/run cache to a fresh directory.
In scratch/R2, repeat via run_checked with the new cwd and these tag/script
pairs (do not reapply the patch to already patched sources).

```bash
run_checked early3 early
run_checked local local
run_checked status2 sessiontest
run_checked words wirestatus
run_checked invariant2 invariant
run_checked inject inject
run_checked rreg rregress
run_checked full full
cmp results/full.trace ~/TCFP-H04/R2/results/full.trace
python3 analysis/transport.py
python3 analysis/audit.py  # expected nonzero at retained cold failure
```

The diagnostic session has a distinct acceptance check. Keep it separate.
In scratch/R2 copy the original analysis/recovered.csv into the scratch
parent's analysis directory or regenerate it there. Then use

```bash
python3 diagnostic/audit.py
python3 diagnostic/pair.py
python3 diagnostic/summary.py
```

Read authorization records in qualification/approval.txt and R2/approval.txt.
The failed campaign is closed. Hardware scripts are one-shot historical
records. None of the steps above open a UART or configure a board.

With the paired table verified, diagnostic/plot.py in R2 renders the
selected measured rows. Run python3 qualification/gates.py in the parent
and python3 analysis/gates.py in R2 to regenerate the two qualification
views. They are separate by design. Prior campaign logs are never input
to a new programming attempt. The application command bytes and readouts
are compared directly to historical JSONL in diagnostic/pair.py, while
diagnostic/audit.py independently recomputes command details from the
golden trace. M timing in the raw summary includes extra snapshot reads
for the first and last check. Do not treat it as pure serialization.
