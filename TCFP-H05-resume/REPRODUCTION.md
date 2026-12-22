# H05-C continuation · private Linux replay

Keep ~/TCFP-H05 and ~/TCFP-H05-resume as siblings. The profiles symlink
in C points to the original verified images. No hardware is needed for
the audit. Run from the continuation root with Bash, Python 3 and the
existing Linux tools. Preserve modification times in any copy because
the historical reader sorts attempts by file time. Do not use python -O.

```bash
set -eu
export PYTHONDONTWRITEBYTECODE=1
sha256sum --quiet -c manifest/delivery.sha256
(cd ../TCFP-H05 && sha256sum --quiet -c manifest/delivery.sha256)
(cd C && sha256sum --quiet -c manifest/{candidate,resume,tworeset}.sha256)
```

Use a separate private copy with original layout for regenerated files.
The audit reads H02, H04 and H05 reference data at original paths.

```bash
(cd C && bash tools/audit && python3 analysis/smoke.py)
python3 analysis/validate.py
python3 analysis/matched.py
python3 analysis/bursts.py
python3 analysis/plot.py
```

The reset-only Icarus 12 bench uses the original source list, H01_SIM,
stable lock after a forced unlock, two 1000-edge asserted intervals,
and 273000 rising edges available after each release. From C in a
disposable copy use bash tools/run tools/two. The installed Icarus
version query printed backend version warnings. Compile and execution
completed. This is a digital mechanism check, with no analog bounce model.
See the parent H05 REPRODUCTION.md for the separate independent full
RTL recompile, implementation and formal scopes.

## Provenance and recovery

The initial pair of C raw attempts is copied byte-for-byte from H05.
The two dedicated post-reset launchers pin the preceding records before
opening. See manifest/resume.sha256 and manifest/tworeset.sha256 in C.
The gaps between capture windows were not monitored. USB node
enumeration uses 100 ms sampling. Receipt times are Linux monotonic read
completion times. No time is assigned to unseen wire activity. All new
session launches used the local Ferrite exec wrapper with exit files.
C/tools/ferrite/history.jsonl records calls. Host tools, firmware and
constraints were unchanged. Only the post-reset checks used isolated
runner copies. Processing a captured failure for the audit never grants
permission to reopen the device.

No hardware command is part of reproduction. Stop on any unexpected input
or failed identity. Keep the last verified profile untouched unless the
owner approves a new exact-image operation. Preferred reliability fallback
is the pinned H05-R image in ../TCFP-H05/manifest/image.sha256 using its
corrected reconnect procedure. For R2 and H02 see ../TCFP-H05/RECOVERY.md.
No new authorization is implied for programming, power changes or resets.

After successful matching, analysis/summary.py reports the selected
fixture counts. To verify historical archives again with no board IO,
run bash tools/run tools/preservation inside C. This requires the
external archive and Vivado cache paths. qualification/update.py
regenerates the scoped ledger after the report exists. The old
qualification ledger remains immutable. The separate delivery checksum
list does not hash itself. C/profiles links to ~/TCFP-H05/C/profiles and
the target files are covered by the checkpoint manifest.
