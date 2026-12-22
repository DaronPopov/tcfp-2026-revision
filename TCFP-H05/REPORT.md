# TCFP-H05 · Private technical report

**Qualified transport recovery for H05-R within the accepted bounded
scope. Partial physical H05-C demonstration.** The physical origin of
H04's two leading zeros remains open. The new transport rule worked
on the tested starts. One host expectation was corrected after a failed
reconnect. The scheduler then produced shorter physical prefix and broadcast
windows during one smoke session. Repeatability and the long physical
workload remain open. See [board checkpoint](STATUS.md) before any action.

## What the host saw

H04 received 00 00 04 01 00 00 after the 52 1D request. The read does
not date the first two bytes. In two new passive historical R2 controls
41,279 and 41,281 bytes arrived during configuration with no request.
All five historical R2 and H05-R loads captured in this investigation
began with 89 zeros followed by FF bytes. The single C load also began
with 89 zeros but contained 23 distinct values in 31,613 bytes.
See [histograms](analysis/bursts.csv) and [timeline](startup/REPORT.md).
Distinct bitstreams, placement and session timing varied together.
A request and true power removal are both unnecessary for the longer
burst. No observation connects a specific historical prefix byte to that
burst. USB loss during power removal, the period before open and activity
at the pad remain blind spots. Host chunks can include buffered bytes.
The most discriminating next experiment is synchronized, independently
authorized observation of TX at the bridge input and USB reception during
configuration. No external wiring was used here.

H05-R keeps R2 logic and its explicit boot initialization. Rebuilding
changed only four header bytes, with identical payload from sync
(results/payload.txt). It isolates receive traffic during the volatile
loader command and records every chunk under a bounded cap. Bytes outside
that interval abort the attempt. An exact handshake, epoch, repeated
snapshot, calibration and grid check precede work. Historical prefixes
still fail response parsing. A valid prior transcript replay is outside
this protocol's guarantees. The register at 1D includes writable mode.
Expecting 04010000 after writing mode 3 erroneously rejected 04010003.
The corrected client checks the exact previous fixture. See
[contract](startup/CONTRACT.md) and [R closure](qualification/R.md).

## Physical coverage

|Stratum|Proposed wider target|Agreed per image|R|C|
|---|---:|---:|---|---|
|Owner power removal + reload|10|1|1 passed|Not run|
|Powered reload|20|2|2 passed|1 passed|
|Warm button reset|50|1|1 passed|Observation aborted|
|Reconnect controls|20|2|2 corrected passes, 1 original failure|Not run|
|Separate replay|1632|1632|1632 passed|Not run|

All four H05 volatile loads violated a strict quiet-during-programming
rule. None had extra bytes outside the specified window in the completed
startup checks. The earlier historical rule checked the actual first
reply, a different observation. No startup bytes were silently discarded.
The aborted C observation was waiting for owner confirmation, with no
request outstanding. No readiness time can be assigned. C powered1 reached
the host calibration check at 219.953 ms from loader return. R load values
were 224.701–336.294 ms. These include host processing and programmed
idle, not physical PLL lock times. No population reliability estimate.

## Matched physical windows

[Cycle comparison](analysis/windows.svg) · [smoke pairs](C/analysis/smoke.csv)
· [R distributions](analysis/classes.csv) · [digital ledger](C/analysis/digital.csv)

|Workload|H02 and H04 R2 diagnostic|H05-R|H03-C / H05-C digital|H05-C physical|
|---|---:|---:|---:|---:|
|Add / subtract|20|20|20|Unrun|
|Multiply|21|21|21|Unrun|
|Direction|20|20|20|20|
|Half|21|21|21|21|
|Short|69|69|67|67|
|Broadcast|44|44|43|43|
|Column prefix|142|142|137|137|
|Row scan|142|142|137|Unrun|
|768-command batch|18684|18684|17917|Unrun|

R replay ALU opcode 4 (division) had 149 samples, minimum 72 clocks,
median, p95 and maximum 132. C did not run these physically.

The H04 column refers only to the separately recorded diagnostic replay
linked by analysis/history.py and analysis/pair.py. C smoke had 12
programs and 27 retirements with exact ordinary bytes and model agreement.
Both six-command prefixes took 137 clocks, saving five (3.52%). Nominal
2.84 to 2.74 microseconds. One broadcast saved one clock (2.27%).
These are paired samples on independently routed copies. For 768 commands
the 767-clock saving and 4.28% higher retirement rate remain predictions.
The R replay measured 18,684 clocks for each of 30 such runs, about
2.055 million retirements/s at nominal 50 MHz. No independent oscillator
calibration. No CPU comparison rerun or speed superiority claim.

I to D is elapsed fabric intervals, first issue through final completion.
Active command sums exclude gaps. B to F adds three launch and one drain
interval in simulation. B_F in physical tables is derived, not a new
physical probe. The first six details are observable and longer programs
supply totals. The isolated edit moves the read address to the completion
edge, preserving registered fetch and the all-tile barrier. See
[C assumptions](C/CONTRACT.md). Host elapsed times include UART and
software. They cannot establish native latency.

## Verification and limits

Both profiles passed separate regressions of 1,633 programs and 64,158
steps including a 512-word extension. The 1,044-program comparison
matched 4,306 retirements. These overlapping datasets are not additive.
Independent staged recompilation reproduced both full traces. Schedule
arithmetic, initialized progress under stable clock and sampled unlock,
and bounded RTL obligations are scoped in [formal notes](formal/README.md).
The simulated idle startup reaches sampled readiness at edge 272186.
No proof covers arbitrary physical register states. The D1 injection
and earlier failures remain distinct. The stalled deadline cannot
establish either a hardware failure or a successful reset.

See [implementation review](qualification/implementation.md),
[resource matrix](analysis/resources.csv) and [gates](qualification/GATES.md).
Twelve scoped passes and three blocked gates. No full physical controller
qualification. Baselines H01–H04 (135, 144, 208, 358), R01, NER and P1
passed before and after via tools/freeze. No original edits, flash write,
external publication or new 49-tile claims. Each profile JSON binds its
image, source manifest, Vivado version and part. The delivery inventory
binds all local records including unsuccessful attempts.
