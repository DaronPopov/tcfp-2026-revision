# Stop and recover

Stop on unexpected input. Do not flush, resend, reuse the log name, reset
or program from a failed branch. Preserve both binary and JSONL. A read
deadline, inconsistent status, unknown state or a disconnect during
measurement invalidates the attempt. Confirm owner control and inspect
both interfaces again. The only expected USB gap is a manual power cycle.

Preferred fallback is the known H04-R2 file under
~/TCFP-H04/R2/profiles/H04-R2/bitstreams/H04-R2.bit
SHA-256 fc85b4411960cf5fb216b9d22ce06f37e7a456aa09cc02fcc904181bbf2c8ceb.
Verify ~/TCFP-H04/R2/manifest/{candidate,builds}.sha256 from that root.
Historical H02 is governed by ~/TCFP-H04/RECOVERY.md. Its initial zero
epoch was rejected, and a separate manual reset was needed.

Only with fresh approval of the specific hash, target and procedure,
use a new isolated run with an empty raw directory, verified runner
and matching manifest. Recheck serial 01 and JTAG 00 A297 identity,
owner availability, PCB conditions and sole access. Use explicit FTDI
serial and openFPGALoader -m for volatile programming as in runner.py,
with passive capture established first. Check STAT, exact protocol version,
mode register, epoch, calibration and zero grid before any authorized
work. Controller-specific timing checks cannot be interchanged. No
flash commands. The original H04 host has no configuration capture and
its historical cold first-access failure remains open.

## H05-C interruption

The immediate verified H05 fallback is profiles/H05-R/bitstreams/H05-R.bit
as pinned by manifest/image.sha256. Only restore with new authorization.
Use the H05-R capture procedure and the corrected register rule for
reconnects. Keep H04-R2 available as the historical fallback.

Do not rerun C/tools/session on the interrupted attempt. It rejects prior
failure by design. Before a new open establish whether one button action
occurred. Preserve the aborted trace. Bind the last verified powered1
record and the intervening empty attempt by hashes in a new isolated run.
Require reset epoch 2 with clean grid and sequence zero if reset confirmed,
otherwise epoch 1 and the complete prior snapshot and grid before any
work. If uncertain, no compute. A missed reset observation cannot be
counted as a continuous capture. Recheck the exact authorized procedure.
