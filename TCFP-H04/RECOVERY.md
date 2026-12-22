# Safe stopping and return to H02

Leave the board unchanged on any rejected frame. Preserve timestamps, bytes
and the most recent successful STAT. A failed session is terminal for this
series. Do not clear the evidence or reuse a log name. Confirm owner availability,
stable board conditions and exclusive FTDI interfaces 00 and 01 ending A297.
Use tools/probe via tools/run for approved discovery. Recheck the baseline
with tools/protect, H02 manifests/candidate.sha256 relative to ~/TCFP-H02,
and manifest/recovery.sha256 relative to this root. Historical fallback is
~/TCFP-H02/hardware/targets/basys3-h02/bitstreams/H02-2X2.bit
with SHA-256 c8f6ba7bfd98a48f399cd6c2736f629df089a62734c003c6f3e43f7295cf45f6.

A restoration replaces the current volatile state and needs new approval.
Use an isolated new copy of the recovery scripts and manifest with empty
physical and results directories. From that root run through Ferrite exec
and bash tools/run, in order, stopping at the first failure or timeout.

1. tools/recover load for the one approved volatile load. Inspect STAT.
2. tools/recover h02 first for the signature and calibration with up to
   32 known answers if valid. Epoch zero stops before launch.
3. Only after explicit owner reset and normal LD0 confirmation following
   epoch zero, tools/recover h02 reset for a new calibrated session.
4. If separately permitted after success, tools/recover h02 reopen
   H02-reset.jsonl to check the exact prior grid, snapshot and next 32.
   Substitute H02-first.jsonl if the initial session passed directly.

Do not use this procedure for H01 or H03. Do not automatically load a
second image. No flash command is part of the procedure.
