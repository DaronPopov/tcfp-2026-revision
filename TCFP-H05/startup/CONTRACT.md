# H05 host protocol 1

Exclusive matched FTDI interface, one owner, already idle or known powered
after a manual action. 115200 8N1 no flow. No parser search, discard,
automatic retry or flush. Observe 200 ms before loading. While the exact
approved -m command runs only, archive up to 512 KiB, never parse those
bytes. Validate all passive read completions against the command interval.
No quiet status is inferred during that interval. After successful return
check STAT and observe a further 100 or 200 ms without any byte. Any
other bytes, overflows, conflicting ownership, timing or identity failure
abort. This is event isolation plus positive session establishment. Quiet
time alone cannot establish readiness. An unobservable USB gap is reported.
Legacy quiet input is graded separately from the actual first request.
Historical pre-open buffering and time of pad control cannot be reconstructed.

Every request retains the 2 ms preflight and 650 ms deadline. Before
work require exact signature, D22E2737, expected epoch, 48340501, two
matching 96-byte records with correct tag, flags and calibration or exact
prior snapshot, and expected grid. Reconnect preserves epoch and snapshot.
Warm increments once. Fresh load starts at one. The trusted closure and
serialized owner link the record to a session. No nonce or message integrity.
An arbitrary replay of an entire valid transcript is outside the model.
Do not send partial requests. After a partial transaction abandon the
session until approved reset. No claim that the legacy parser times out
partial inputs. Program results require every byte, record sequence, cycle
and mask-derived detail. No redefinition of epoch zero or stale validity.

Clock model after sampled low lock, released button, clean RX idle and
uninterrupted lock. Two synchronized lock samples, 262144 settle edges,
10039 calibration counts and one snapshot edge yield 272186 clocks from
the first high lock sample through coherent idle flags. The first 128
settling edges overwrite persistent session fields. One good boot write
under reset after the last fault suffices for epoch one and no exhaustion,
irrespective of the previous epoch and exhaustion. No arbitrary corruption
of the synchronizer, terminal counter or subsequent clocks assumed. No
work while waiting. A ready idle snapshot is not valid measurement data.
Entry and exit of execution preserve command boundaries. Reset cancels
outstanding work. Exhaustion or sequence saturation requires a new session.
Progress is a recurrence plus simulation and scoped SAT, not a full-chip proof.

Proposed reduced campaign per final image. Two powered starts with 0 and
100 ms extra delay, one manual reset, one owner power cycle plus approved
volatile load, two reconnects and separate replay. Twelve smoke cases
on powered1, one prefix per other start and full H02 replay. No retry.
Full targets remain 20 powered, 50 warm, 10 cold and 20 reconnects.

## Corrected host revision

The first implementation treated register 29 as immutable. First reconnect
failed before calibration. Physical/raw paths in this project use lower
case physical. See physical/raw/reopen1.jsonl. The host received 040100
then 03, exactly the programmed value. tcfp_cmd_interface.v 409 and 492
define write key and readable mode bits. results/mode.log covers read,
burst write and second read. Fresh loads and resets require 04010000.
Resumed sessions predict all 32 bits from the previous recorded fixture,
checking its actual setup TX and absence of a later override in that packet.
All 1044 fixtures use that field. Do not mask either bit. The stopped
session transmitted just 521d so the last committed state is still powered2.
tools/fix.py derives physical/corrected.py. manifest/correction.sha256 pins
both records. No original result was replaced. Two corrective reconnects
and the replay have separate authorization and IDs. Keep original launcher
and raw records even though the corrector replaces it for reconnects.
