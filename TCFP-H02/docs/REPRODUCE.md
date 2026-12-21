# Local reproduction on the original Linux host

Run from /home/daron/TCFP-H02. Preserve external roots ~/TCFP-H01, ~/TCFP at 57394d3d396dd6507a7cb808b9367fd46b4188e4, NER roots and both ~/.cache/tcfp-h0{1,2}/release trees. Manifests use absolute references. Python assertions must be enabled. No dependency changes. Verify the following offline before any replay.

~~~bash
export PYTHONDONTWRITEBYTECODE=1 GIT_OPTIONAL_LOCKS=0
sha256sum --quiet -c manifests/delivery.sha256
sha256sum --quiet -c manifests/inputs.sha256 manifests/candidate.sha256 manifests/implementation.sha256
(cd ~/TCFP-H01 && sha256sum --quiet -c manifests/H01.sha256)
python3 software/records.py
~~~

For report regeneration use a separate copy of the H02 directory on the same host. Run python3 software/fit.py, python3 software/analyze.py and python3 software/plots.py in order. Outputs go to results. Anonymous paths in simulation exit messages depend on local tools. Exact inputs and raw recordings remain in the original. Recheck the independent evidence with bash tools/run tools/protect. The resource wrapper requires user systemd, timeout, GNU time and a 16 GiB disk reserve. No native Windows support.

## Digital workflow

Use a new copy and fresh cache directory. Change only the cache assignment in that copy of tools/run, derive sources there with python3 tools/derive.py, copy hardware constraints unchanged and compare new source bytes with manifests/inputs.sha256 by basename before building. Keep signed outputs and records separate. For each script below use a new label as shown, verify results/LABEL.exit equals zero and review its log. The Ferrite RPC return alone cannot establish success.

~~~bash
python3 tools/ferrite/exec.py LABEL bash tools/run tools/digital
~~~

Run digital, baseline, wire, unit and cpu sequentially. Digital regenerates H01 fixtures independently and appends the repeat sweep. Baseline compares the uninstrumented RTL and writes the independent trace. The original base run exited 1 solely on Icarus source location in the final finish message. software/records.py normalizes just that marker and checks every raw event and all monitor entries. See results/comparison.log. Wire checks real 8N1 simulation. Unit includes the pinned Lean 4.19.0 audit. Recovery is a separate diagnostic requiring the original rejected file. Inspect reads the signed checkpoint. No full-size implementation job.

For Vivado 2025.2 use tools/fit release 2 in a fresh cache, then review the routed reports. Bind the approved route.dcp SHA from within that directory to the working copy of manifests/route.sha256. Use tools/sign and review signed.rpt, output budgets, CDC, clocks, DRC and exemptions. Append the reviewed signed.dcp hash to the same manifest. Run tools/bit only with a fresh empty bitstream destination after signoff. No timing exception changes beyond the same H01 zero-minimum output budget. Reproducing timing does not grant hardware authorization. Do not reuse any configuration RPC from history.

## Ferrite and physical evidence

Local stdio ~/.cargo/bin/ferrite --mcp 0.1.0 SHA-256 17b82381cf221ebe0eaa7f9cca873eb11da07c96298039f2b1af45fc8470b66e matches H01. PATH also has a different ~/.local/bin/ferrite. The inspected source checkout is 15a001923c850986b7cd0f7ecff446b4ebb4c8cd. Binary build revision unverified. The persistent session was offline. See tools/ferrite/schema.json and history.jsonl for health, job inventory, installed RPCs, command arguments, results and timestamps. Local authoring and offline postprocessing used the shell. Ferrite exec ran bounded tool jobs and the explicit device adapter. H01's registered UART helpers use auto-selection with incompatible defaults and do not decode M.

The recorded sequence was discover, load once, trial (rejected), recovered and campaign. See BRINGUP_RECOVERY.md before any further interaction. The adapter holds a single lock, verifies USB metadata and uses exclusive Linux termios with 650 ms packet deadline and 2 ms preflight quiet guard. No implicit retry. Session B differs from the original reader only by excluding the exact digest of the rejected startup from prior successful epoch discovery. The rejected file is mandatory in the checks. Future replay needs fresh paths, separate authorization and explicit prior session binding. Never reproduce the cold fault intentionally on a live board.

Run python3 software/detail.py after analyze.py for cases, per-stage and transport packet summaries. All distributions use the ordinary median and nearest-rank p95/p99. Upper ranks in small groups such as three half probes simply select the maximum. Treat them as order statistics of this set, without population inference.
