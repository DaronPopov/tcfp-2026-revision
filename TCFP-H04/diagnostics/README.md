# H04-D1. Read-only diagnostic session only

The status word avoids depending on M or compute admission. No changes to
clock, pins, arithmetic or reset from R. No debug hub. The existing parser
captures one 32-bit word on request in the fabric domain. There is no memory
of earlier edges. Reads are distinct samples, bracket the epoch query with
identical status values, and must be taken at quiescence. Never treat these as
a trace of GWE, lock or the first increment.

After 521d signature, 76 returns D1 in the high byte, bits 21 through 16
armed, exhausted, terminal count, usable, nonzero epoch and reset. Low 14
bits give the unsigned delay count. 65 returns the epoch. 56 is the original
R status, 76 checks stability again. These are the only planned probes.
D12E2737 predicts an armed, usable generation at count 10039. D1082737
predicts a settled counter with zero epoch and no admission. An exhausted
flag or missing terminal count would instead implicate another prerequisite.
A working D1 does not refute recorded H04-R failure because routing changes.
No application work, reset command or automatic recovery. The real byte
protocol for the new probes was exercised to TX launch by tools/diagnostic.
