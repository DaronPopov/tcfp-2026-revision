# Local replay and recovery

Linux workstation only. Use /home/daron/TCFP-H03 as the read-only delivery. ~/TCFP is the canonical checkout at 02afddf6a2500c557f26adb04ce35526da74c457. Also keep both ~/TCFP-H01 and ~/TCFP-H02 plus external roots in their manifests. No remote fetch, native Windows port or changes to pinned dependencies. Run offline with Python assertions enabled.

~~~bash
export GIT_OPTIONAL_LOCKS=0 PYTHONDONTWRITEBYTECODE=1
sha256sum --quiet -c manifest/delivery.sha256
sha256sum --quiet -c manifest/R1.sha256 manifest/candidate.sha256
python3 simulation/audit.py
python3 physical/offline.py
python3 physical/transport_test.py
bash tools/run tools/protect
~~~

Work in a fresh independent copy for regeneration, including derived tables and plots. Use a fresh cache path in that copy of tools/run. Change nothing in H01 or H02. The discovery client is based on the pinned H02 stdio client and uses ~/.cargo/bin/ferrite --mcp, version 0.1.0 SHA-256 17b82381cf221ebe0eaa7f9cca873eb11da07c96298039f2b1af45fc8470b66e. The source checkout 15a001923c850986b7cd0f7ecff446b4ebb4c8cd is a discovery reference, binary source revision unknown. See baseline/*.json, tools/ferrite/schema.json and history.jsonl. Persistent session offline. Use blocking exec with explicit cwd, exit files and process postconditions. Never replay hardware RPCs from history. Auto-discovery and the legacy serial helper do not enforce the session checks. Tooling and board adapters are unchanged outside this root.

## Digital-only build

Use a new alphanumeric label per command. For example, python3 tools/ferrite/exec.py fresh1 bash tools/run tools/reconstruct. Check both results/fresh1.exit and .log. The resource wrapper sets 8 GiB memory, no swap, at most two CPU equivalents, low priority, 1200 s per job, 16 GiB disk reserve. Run implementation jobs sequentially.

1. Run tools/reconstruct before deriving RTL. It recompiles the H02 missed-write injection from original sources and compares the result with the original 96-byte reply. tools/protect checks original and Git-imported manifests and the external evidence through the original guards.
2. Run python3 tools/derive.py in the fresh copy. Check content identities by basename and source ordering against manifest/R1.sha256. Relocated source lists contain absolute paths. Rebind those working-copy path references only. H02 and H01 inputs remain external. The checked-in R0 directory is a diagnostic copy from before rejection. Its sources file originally referenced the working R slot. To reproduce that attempt use tools/derive0.py in another clean workspace. manifest/inputs.sha256 is the historical list for that slot before replacement, not a current R1 checksum. The additional signoff report commands in profiles/R0/vivado/signoff.tcl are used for both reviews. They add no timing exceptions.
3. Run tools/unit, tools/local, tools/start, tools/rregress, tools/full and tools/pipeline. The full job uses the original C++ oracle for the additional 512-word case. The script keeps the larger simulation log under the cache path printed in results/full.log. Run python3 simulation/audit.py and python3 analysis/ledger.py. tools/pipeline regenerates H02 events. The final H03 trace comparison changes only M version and Icarus finish path. The original unit harness incorrectly expected flags zero after calibration. unit-initial.sv and results/unit.log retain that error. The accepted harness checks zero during reset and flags 8 after calibration. Negative controls intentionally trigger simulator failures.
4. For a fresh R1 implementation create a working manifest with source paths for this copy and fresh labels for the three prerequisites in tools/implementR. Ensure those exact tests exited zero. Use the H01/H02 Vivado 2025.2 default implementation strategy and same PLL, XDC and zero-minimum output budget. Review the fresh signed timing and CDC, DRC, reset and method reports separately. tools/bitR requires an empty destination and the reviewed route and signed DCP hashes. No fresh image inherits approval.

## Physical boundary

An image change loses prior volatile state. Check the owner, model, power, wiring, stability, explicit device pair, absence of other clients, unmodified digests, signed timing and the current session plan. The board power switch is documented in the [Digilent manual](https://digilent.com/reference/_media/reference/programmable-logic/basys-3/basys3_rm.pdf). Only the owner performs a power cycle or reset and confirms it. Never change jumpers, flash or board wiring. A JTAG ID does not identify the PCB revision or the loaded image. A new configuration needs a fresh explicit authorization binding image, device and scope. No rollback is automatic.

Use tools/probe only for read-only device discovery with permission. See tools/session and physical/runner.py for the explicit adapter. A fresh authorized session requires a new log identifier and checksummed bitstream, tools and vectors. Powered and cold actions each write SRAM once using the explicit serial, verify STAT and run one prefix. Warm action follows an owner-confirmed reset. Reconnect opens a new exclusive owner and verifies exact prior snapshot and grid. Replay begins from an authenticated previous record. tools/series is bounded to 20 and halts on the first failure. All jobs must be serialized. Never restart a failed series or overwrite a prior log. Stop on any mismatch, stale bytes, heat, loss of lock, uncertain programming or timeout. Retain the last raw bytes. For authorized fallback verify ~/TCFP-H02/manifests/candidate.sha256 from that root and follow its docs/BRINGUP_RECOVERY.md in fresh logging space. H02's original epoch defect still applies. H01 fallback similarly requires separate approval. Do not use this documentation as authorization.

## Actual R1 evidence replay

Use tools/implementR for R1. It reuses the reviewed Tcl with extra report calls stored in profiles/R0/vivado. The archived R0 checksum listing refers to the earlier source slot. The active bitstream, fallback manifests and R1 inputs are independently hashed. tools/seal.py creates new manifests exclusively for a new delivery. Do not regenerate signed manifests in place.

The offline programs below write derived data and must run only in a fresh local copy. The historical failed physical run is expected to be rejected by analysis/audit.py. Use analysis/incident.py for the two timeout observations. There is no accepted physical trajectory. No new load, reset or serial traffic should be attempted from this record.

~~~bash
python3 analysis/incident.py
python3 analysis/resources.py
python3 analysis/ledger.py
python3 analysis/compare.py
python3 analysis/plots.py
python3 qualification/ledger.py
~~~

For the C1 trial run tools/experiment.py with Python then tools/trialC under the same digital wrapper. Rall is the R1 byte test output. The independent program duration uses original model steps and three-clock gaps. formal/Schedule.lean runs with tools/proof. The initial proof run used a reserved Lean keyword. The accepted revision names the same statement prefixSpan. No new axioms or admitted terms. Signed timer export uses tools/net. The unmodified generated functional cell netlist is external under the raw path in results/timerNet.log. tools/conetest uses local vendor unisim models, controlled released reset, a nominal clock and no path delays. Other top-level inputs are left unconnected outside the observed cone. This checks only epoch and admission. It does not simulate configuration or the complete physical serial path.

Two pre-R1 lists use the original staging pathname. The initial combined check found the later review Tcl digest differed from the original Tcl at that path. The R0 copy contains the extra report commands actually invoked for both reviews. The original unextended H02 Tcl is retained in R1. Mapping every file to R0 also mismatches the original pre-review Tcl. Resolve both historical lists as follows, retaining all expected hashes unchanged.

~~~bash
set -o pipefail
sed '/signoff.tcl$/!s@profiles/H03-R/@profiles/R0/@' manifest/inputs.sha256 | sha256sum --quiet -c -
sed 's@profiles/H03-R/@profiles/R0/@' manifest/review.sha256 | sha256sum --quiet -c -
~~~
