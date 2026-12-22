# H04 · Historical processor recovered, reliability qualification failed

**H02 recovered after owner reset.** Using the original volatile image,
we reproduced the rejected epoch zero frame before any work. The same
board then passed 32 cases twice in epoch 1, separated by a UART reopen.
116 command retirements and zero observed mismatches. These were separate
runner sessions on one reset, not independent power starts.

**H04-R failed its first powered start.** The approved configuration
e1d6d8f2e6f1bda9caa72ee5e93f9ec55d984347c2d6ac4e08501c4c2822b90f
returned signature 04010000 followed by 48340400. The 483404 prefix
identifies this protocol, the zero low bit means not ready. Two V reads
after a separately authorized reopen about 27 seconds later returned the
same word. An owner-confirmed button reset and approved diagnostic again
returned that word. Normal LD0 reported. No M requested and no compute
sent on this image. The epoch is unknown. The raw runner label “length
or value mismatch” refers here to a four-byte value mismatch.

Stratum | Full target | Agreed | Qualification attempts | Separate diagnostics
---|---:|---:|---:|---
Powered load |20|20|1 failed|0
Power removal |10|1|0|0
Warm reset |50|1|0|1 still unready
Reopen |20|20|0|1 still unready

No repeat-until-pass. The fault precluded the physical 1,632-case replay.
See physical/raw/powered1.jsonl, diagnostic.jsonl and warmcheck.jsonl under
physical. The last two are diagnostic only. No pooling across configurations.

## Results by evidence level

H04-R initializes epoch 1 directly and preserves command timing. New gates
apply at idle dispatch, leaving signature and V accessible. Under controlled
clock/reset the routed timer fragment reached epochs 1 and 2 and count
10039. Actual physical status disagreed with the expected readiness.
See results/post.log, [contract](fault-analysis/contract.md), [forensic
analysis](fault-analysis/REPORT.md) and [routed metrics](analysis/resources.csv).
The signed checkpoint contains 31 zero epoch INIT values and one set bit
at index 0. This is a build observation only. A reset samples armed to
advance the epoch. It cannot inherently recover corrupted persistent state.

The 1,044-program simulation matched all 4,306 reference retirements.
Full replay adds one 512-instruction stress fixture to 1,632 schedules
for 64,158 retirements. Trace matched H03-R after tag normalization.
The independent repeat matched the whole H04-R trace. These runs verify
sampled behavior and do not supersede the physical failure.

Workload | H02 recovered cycles | H03-C historic simulation | H04 physical
---|---:|---:|---
Add |20|20|unavailable
Multiply |21|21|unavailable
Broadcast |44|43|unavailable
Prefix and row |142|137|unavailable
768 commands |not repeated|17917|unavailable

H02 historical long run was 18,684. H03-C changes continuing RAM address
preparation at retirement. It saves a gap interval, leaving the original
9 + 9 + 2 add command unchanged. See ~/TCFP-H03/analysis/digital.csv and
experiments/CONTROLLER.md. Counts span first issue to last done, plus
three lead and one drain clock for the broader program interval. UART
remains separate. Nominal 50 MHz gives 20 ns per clock with no independent
calibration. H04-C is blocked. No physical gain, 49-tile execution, ASIC
claim, timing-corner coverage or update to earlier gates.

## Diagnostic boundary

On authorized D1 SHA-256 24e8302ab64fb04f17795adafea811dcc18b75746c6860d670753ac8e8ba0d38
the board replied 04010000, d11a2737, ffff3ff4, 48340400, d11a2737.
The equal status words bracket the epoch. Count 10039, ready predicate for
the delay true, armed false, exhausted true, epoch nonzero, reset low,
admission false. See physical/D1.jsonl, diagnostics/README.md and
results/reviewD.txt. No compute. This establishes a specific blocker on
D1. The counter is terminal but does not by itself verify all calibration
deltas. The values are incompatible with legal steady-clock RTL evolution
from the specified initial state. Exhaustion can only be set at all ones,
where increment is suppressed. The reported epoch is not all ones. Given
correct readout this points to a startup state fault or another deviation
from the modeled transition system. The reads cannot resolve pre-lock
timing, readout corruption, GWE or other physical causes. D1 costs 19 more
LUTs and 4 fewer FFs than R after optimization. It does not identify the
unobserved epochs on H03 or R. No ILA involved.
## Follow-up variant H04-R2

The matching physical fault state injected into D1 remains through warm
reset in four-state simulation. Repeated synchronous initialization while
the clock settles recovered that injection on H04-R2. The design assumes
sampled initial unlock and no subsequent upset. Button-only reset has a
different meaning from loss of PLL lock. Details and scope in [R2](R2/README.md).
The invariant proof and mutation controls distinguish the normal transition
system from corrupted initial state. They do not prove that the PLL caused
any earlier failure. See R2/results/{invariant2,inject,early3,full,rreg}.log
and R2/profiles/H04-R2/profile.json. SHA-256
fc85b4411960cf5fb216b9d22ce06f37e7a456aa09cc02fcc904181bbf2c8ceb.

## Physical R2 campaign and stop

The exact authorized R2 succeeded on 1 of 1 powered loads attempted (20
planned) and one owner-performed warm reset (one agreed, 50 full target).
The first fresh record had epoch 1. The reset record had epoch 2. Twelve
smoke cases and one warm prefix passed, 33 total retirements. The first
readiness observations were 110.761 ms after loader return, including STAT
and transport, and 79.679 ms from the warm runner anchor, not from the
physical button. Both prefix inputs and the warm prefix measured 142 clocks.

The owner confirmed one board power-off/on, followed by fresh configuration.
This one true power cycle of one agreed (10 full target) **failed at the
initial signature**. STAT 0x501079fc and later normal LD0 did not establish
protocol readiness. The host logged 521d then 000004010000 instead of
04010000. Six bytes, no timeout. No M, calibration or program followed
in that attempt. Zero of 20 campaign reconnects were run. The remaining
loads and normal campaign replay were canceled. See R2/physical/raw,
R2/analysis/startups.csv and R2/results/acceptance.log. The strict audit
correctly returns nonzero. No retry or inferred epoch for that attempt.

The first write began 2.407 ms after the open marker. First read was
13.275 ms after queuing with all bytes observed within another 2.846 µs.
The local interface latency_timer read 16. This is consistent with buffered
delivery of earlier bytes alongside a reply but does not date bytes on
the wire or identify their source. The two leading zeros could be startup
traffic, an electrical transition seen as serial data, queued USB data
or another framing fault. There is no evidence here that distinguishes
these. Do not trim prefixes or flush evidence. Offline replay through the
real comparator rejects the six bytes together or split (R2/results/transport.txt).

After separate approval, one reopen observed 100 ms of quiet and returned
the exact signature about 31.76 seconds after the failure, D22E2737, epoch
one, ready status and two identical valid calibration records. No compute.
See R2/physical/cold-diagnostic.jsonl. This establishes later communication
only. It cannot show that adding a sleep would fix first access.

**Recommended next test.** Capture the identified UART passively before,
during and after a separately approved configuration. Timestamp every
unsolicited byte before sending any probe. Compare powered and true
power-removal strata and correlate with qualified TX launch observation
if needed. Preserve the strict four-byte comparator. Stop on unsolicited
traffic. Do this before reconsidering controller changes.

## Reproducibility and preservation

Linux Ferrite stdio, serial tool openFPGALoader v1.0.0 and exact tool hashes
in baseline/host.sha256. See [tool review](baseline/TOOLS.md). Original
main revision 02afddf6a2500c557f26adb04ce35526da74c457. External history
checks include H01 135, H02 144, H03 208, NER-05 baseline 3,836, NER-06
baseline 11,874 and 216 artifact entries. Counts overlap and are not additive.
The H03 manifest path mappings retained by tools/protect correspond to
the earlier review build. No replacement of expected hashes. R01, P1,
historical gates and all original evidence remain separate.

Each build used up to two Vivado threads inside an 8 GiB scope, 200% CPU
quota, no swap, 1,200-second limit and a 16 GiB free-space floor. Separate
routes, no concurrent implementation jobs. Maximum RSS reported by time
for the three route scripts was 2,439,412 KiB at most, not aggregate
host memory. No heavy original netlist jobs. Large rebuild products
remain under ~/.cache/tcfp-h04 and ~/.cache/tcfp-h04-r2. Do not evict
these paths without first preserving the referenced products.

## Separately authorized post-failure diagnostic replay

The unchanged R2 image passed a fresh passive precheck, signature, D2,
epoch, V, repeated calibration and zero-grid verification. It then passed
**1,632 executions, 63,646 retirements, zero output or program cycle
discrepancies**. No failed attempts in this separate session. 1,020 fixture
IDs including the original 1,000, 1,017 distinct complete ordinary packet
sequences. All six ordinary request and reply pairs for every execution
match the historical H02 sessions byte for byte. Telemetry has a distinct
tag and timestamps. Every physical span matches the simulator and model.
Only the first six per-command details are captured for longer programs.
The comparison uses total command counts and full spans for those programs.

[Selected results](R2/diagnostic/analysis/matched.svg) · [All paired rows](R2/diagnostic/analysis/comparison.csv)
· [Distributions](R2/diagnostic/analysis/classes.csv) · [Session totals](R2/diagnostic/results.txt)

Add 20 clocks, multiply 21, broadcast 44, prefix and row 142. The
768-command test took 18,684 clocks, nominally 373.68 µs or 2.055 million
retirements per second within that window. Median ordinary transaction
95.963 ms, p95 96.122 ms. Additional telemetry median 16.010 ms.
No controller speedup claimed. This replay is separate from 13 earlier
R2 smoke and warm executions and from the H02 recovery sessions.

**Final state.** At the owner's request R2 was left configured on …A297.
Last validated record epoch 1, sequence 1,632. No subsequent reset,
reconfiguration or flash write. No live status guarantee after disconnect.
H02 is the verified historical fallback with the documented reset caveat.
[Recovery](RECOVERY.md) requires new approval. End checks in results/endcheck.log
match results/before.log for all protected scopes. About 38 GiB disk free.

The [original R ledger](STATUS.md) preserves the first failure.
The [R2 ledger](R2/STATUS.md) supersedes it only for the new candidate.
R2 has 10 PASS, 1 FAIL, 3 BLOCKED and 2 NOT RUN. Historical baseline
recovered, fault isolation partial, physical first-access qualification
failed, controller work blocked. No new commits, publication or push.
