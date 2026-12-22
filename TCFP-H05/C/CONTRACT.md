# C test scope

Bounded transport contract accepted by owner call_502c126e56a1439c8cf7a7aa18102498.
Use ../startup/CONTRACT.md with the corrected reconnect path from the start.
No H05-R exception for a failed reconnect is present. Two powered loads (0
and 100 ms additional idle), one warm reset with handle retained, one owner
power cycle with enumeration gap and fresh load, two reconnects (0 and
100 ms extra), one independent runner restart for full replay. Require
all sessions to pass with no retries. Capture during loading only as
specified. One prefix each, 12 fixtures instead for first powered, 1632
for replay. The six-command prefix must now return 137. No new wire tag,
so identity depends on hash, observed load and changed multi-command
windows. Stop at the first unexpected result. Permission separately required.

## Retirement relation

Match the kth issue to the kth D with the same ordered command, four
tile words per tile, same participant receipts relative to issue, same
program completion and ordinary UART payload. Normalize I timestamps,
retain program start and drain. Require each program to finish by the
testbench deadline. At D the array clears busy and enters S_DONE
(tcfp_toroidal_array.v 257). Only on that completion in PR_WAIT, for a
continuation, select the same index as R (increment or repeat start)
and also register it as read address. See changes.diff. The read at
tcfp_cmd_interface.v 1608 requires PR_FETCH. PR_DECODE issues from that
registered word. First launch still tests busy. End of program is unchanged.
This argument assumes stable program memory, sole issuer, no concurrent
writes, no reset during work, running clock and legal finite schedules.
No overlapping next computation. No readiness dependency on host polls.

Schedule.lean proves the arithmetic conditional on per-command durations
and legal index bounds. Direct comparison checks those premises on the
fixtures including variable divides. The physical monitor summarizes
after six details. Extra internal order beyond those entries is digital
evidence only. No theorem for arbitrary host backpressure, interrupted
writes or all hidden state. Mutations in tools/negative exercise PR_FETCH
removal and bypass of array_done only in disposable simulation.
