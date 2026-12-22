# Private Linux reproduction

Use the installed user tools only. Keep ~/TCFP-H05, its external archive
roots, caches and exact absolute paths. In the delivery directory verify

```bash
sha256sum --quiet -c manifest/delivery.sha256
sha256sum --quiet -c manifest/{candidate,builds,R1,correction}.sha256
bash tools/freeze
```

Read-only fallback identity is checked by the H04 chain. In a separate
private copy of this delivery with PYTHONDONTWRITEBYTECODE=1 run
python3 simulation/transport.py, python3 analysis/payload.py and
bash tools/audit. Raw files retain chronology via original mtimes.
Preserve those with cp -a. Use a new user cache path in tools/run for
simulation or implementation. The following commands do not access hardware.

```bash
bash tools/run tools/independent
bash tools/run tools/proof
bash tools/run tools/idle
bash tools/run tools/invariant
bash tools/run tools/inject
bash tools/run tools/mode
```

For a separate Vivado build in the disposable copy, bind the source list
to verified inputs. Check manifest/R1.sha256, use tools/implementR and
update the disposable tools/checkroute.py cache location. Check signoff
before bitR. Do not use a preexisting bitstream output directory.
Original approval cannot transfer. See tools/ferrite/history.jsonl for
the real applied commands, results/*.exit for child exit codes. Ferrite
local stdio exec invokes tools/run with user systemd scopes. The correct
success criterion includes the raw postconditions. No native Windows flow.

From the staged root use C as the working directory to repeat the C
checks. Its tools/run uses the distinct tcfp-h05-c cache. In a copy
rebind sources to the staged profile, keep the R comparison data at
../results, and use separate output paths. The corresponding commands
inside C for the scheduler are

```bash
bash tools/run tools/sim 2 1044 C
bash tools/run tools/full
bash tools/run tools/negative
python3 analysis/compare.py
bash tools/run tools/independent
```

These compare all four tile states after each retirement with the model,
then compare relative event traces. See C/CONTRACT.md. For the raw audit
use bash tools/audit in each staged profile root. analysis/bursts.py in
the parent reads only retained binary captures. No authorization for a
new hardware run is implied by these offline commands.

## Interrupted C campaign

C/tools/audit requires the complete corpus. For this partial delivery use

```bash
(cd C && sha256sum --quiet -c manifest/{candidate,builds,R1}.sha256 && python3 analysis/audit.py && python3 analysis/passive.py && python3 analysis/smoke.py)
python3 analysis/bursts.py
python3 analysis/plot.py
```

The full pairing script analysis/matched.py requires a future independently
authorized complete C replay. No data are synthesized for missing cases.
C/formal contains copies of common proof inputs. Read the shared proof
limits in formal/README.md against the root results. C simulation and
Yosys logs are separate. Inventory verification should be done before
any disposable regeneration.
