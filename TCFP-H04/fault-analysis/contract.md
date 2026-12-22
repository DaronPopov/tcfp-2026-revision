H04-R derives from H02. Under stable configuration, running PLL and completed
button/lock synchronization and settle, leave RX and TX on the H02 reset tree.
Only complete legal frames after reset are supported. Discard partial transactions
on reset, reopen with an independently identified session. Probe R 1d first.
V (56) returns 483404 followed by one status byte (bit 0 ready). Until ready
permit only R and V. Other idle opcodes get the same not-ready status. Do
not stream payloads or pipeline probes. M after ready returns the original
96 bytes with tag 48303401. Require calibration and nonzero epoch before work.
FPGA INIT allocates epoch one, independent of the first operating edge.
Arm only after calibration. First sampled reset after admission advances
once, clears snapshots and disarms. Resets before admission coalesce.
Epoch exhaustion blocks further work until configuration. Sequence saturation
invalidates new records. Epoch is local to a load. Associate by load, epoch,
sequence and output. No change to issue, commit, retirement or capture.
