# H05-C · physical results after resumption

**Measured same-workload improvement on the four-tile Basys 3. Partial
startup qualification.** The controller saved exactly one clock per
inter-command gap on the measured corpus. The host protocol isolated
configuration traffic. Its physical source remains unresolved. A warm
reset observation expired and the first subsequent check rejected an
unexpected epoch. The later successful diagnostic did not replace them.

## Paired measurements

[All 1,632 pairs](analysis/matched.csv) · [Distributions](analysis/distributions.csv)
· [Historical comparison](analysis/windows.svg) · [Raw sessions](C/physical/raw/)

|Replay group|Executions|H05-R clocks|H05-C clocks|
|---|---:|---:|---:|
|Add|62|20|20|
|Subtract|59|20|20|
|Multiply|175|21|21|
|Divide|149|72–132|72–132|
|Broadcast|111|44|43|
|Column prefix|114|142|137|
|Row scan|109|142|137|
|768-command batch|30|18,684|17,917|

Selected groups only. All 30 batches saved 767 clocks, 4.105% fewer.
At nominal 50 MHz that gives 373.68 to 358.34 µs, or 2.055 to 2.143
million command retirements/s (+4.281%). Each six-command scan saved
five clocks, 2.84 to 2.74 µs. No increase in isolated arithmetic speed.
The 149 divides retained identical paired counts, median and p95 132.
A command retirement is the throughput unit. No inferred arithmetic
operation count, CPU advantage or 49-tile claim.

The replay retired 63,646 commands. Of 1,632 executions, 848 shortened,
784 were unchanged and none regressed. Independent reconstruction from
UART chunks verified matching commands, ordinary response bytes, state,
monitor detail and agreement with predicted cycles. Zero replay timeouts,
output errors or cycle mismatches. See [validation](analysis/check.txt).
There were 1,020 distinct fixture IDs including all original 1,000,
and 1,017 distinct ordinary transcripts. Sum of disjoint windows fell
from 1,565,565 to 1,503,551 clocks. This excludes gaps between host
transactions. Median ordinary host time was 95.971 vs 95.973 ms and
additional telemetry about 16.010 ms for both.

Counts use first issue to last retirement. B to F adds four modeled
clocks. Only the first six command details are directly observable on
long streams. The full replay ran once per profile. Prefix fixture zero
also repeated across seven successful sessions per profile, including
independent loads. The 30 long runs were within one replay per profile.
Time conversions assume the configured frequency. No independent clock
calibration. See [digital scope](../TCFP-H05/C/CONTRACT.md) and
[implementation](../TCFP-H05/qualification/implementation.md).
The exact C route at 50 MHz used 11,605 LUTs, 10,303 FFs, 52 DSPs,
0.5 BRAM and 21,973 routed nets. Setup +1.701 ns, hold +0.024 ns.

## Startup evidence

|Agreed C category|Observed|
|---|---|
|Two powered loads|Both passed including 12 initial smoke cases|
|One manual cold cycle plus reload|Passed at epoch 1|
|One isolated button reset|Incomplete. Two owner-confirmed presses in the observation gap|
|Two reconnects|Both passed with prior snapshot and grid|
|Additional diagnostic|Epoch 3 and 137-clock prefix passed after prior rejection|

Across successful sessions 1,649 programs and 63,703 retirements were
verified, including diagnostics. See [chronology](STARTUP.md) and
[attempts](C/analysis/startups.csv). All three loads violated a legacy
quiet-during-configuration expectation. Observed bytes stayed within
the authorized loader interval. No assertion about unseen periods.
The time to host calibration observation after load was 219.95–315.74 ms.
No unrestricted reliability inference. The original H04 failure stands.

**13 scoped passes, two blocked gates.** [G04 and G13](qualification/GATES.md)
prevent full qualification. G14 establishes the measured result in this
corpus only. The most useful next test is a separately approved, continuously
observed single reset with the listener armed before the action and an
explicit completion signal independent of chat latency. This would address
G13. G04 still needs independent evidence separating line and bridge behavior.

## Final state

H05-C was left running as authorized on …A297 at last verified epoch 1,
sequence 1635. UART closed. Flash untouched. PCB revision unknown.
SHA-256 e94218dff937cea30f493c34ded82ffac9de1546888226a6d4f57ebbb75adb67.
No further reset or restore. See [recovery](REPRODUCTION.md).
All 340 sealed checkpoint files and prior archive checks passed again.
No public changes. The original checkpoint remains the authority for
the source, proof, timing and historical qualification records.
