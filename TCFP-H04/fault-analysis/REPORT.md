# Two first-access failures

See analysis/recovery.py for byte comparisons, results/before.log for original
digests and physical/H02-*.jsonl for the recovery sequence. UTC on Dec 21.

H02 ended configuration at 20:19:35 UTC in its own log. The first recorded test
at 20:20:40 returned six complete replies including 96 bytes of M, a zero epoch,
zero sequence, ready flag 8 and deltas 1/2/10/100/1000/10000. In H04 the first
test at 21:07:15 reproduced all six requests and replies byte for byte on the
same historical bitstream. Both hosts rejected the record before work. Neither
first access establishes power removal. One owner reset restored epoch 1,
then a reopen preserved state including the complete last record. The two
sessions match historical and independent predictions at every fixture.
64 samples, 32 different fixtures, 116 retirements. Median ordinary host interval
95.9583 ms excluding M. Prefix/row 142 and broadcast 44 measured clocks.

H03-R received nothing after 4d at 20:52:43 or 521d at 20:53:38.
Both timeouts exceeded 650 ms. LD0 and JTAG support activity on the board
but cannot identify a received byte. No epoch was observed. The last confirmed
boundary was host write acceptance followed by no host-visible bytes. These are
different observations even if an initialization problem could explain both.

## Evidence and falsifiers

* Strong H02 mechanism, physical trigger unresolved. In H02 rtl/h02_timer.v
  resetting starts low, samples reset on every edge and only permits epoch
  increment on the first asserted sample. The signed inspection in
  ~/TCFP-H02/results/inspect.log shows FDRE zero initialization and common
  epoch enable, versus a permanently enabled resetting flop. The release
  stretch in h01.v cannot restore a missed first enable. The archived digital
  injection matches every M byte. A warm, clocked reset advances once.
  This supports missed allocation, but does not observe PLL acquisition,
  GWE skew, the first edge, or an individual physical flop. Capturing the
  enable and epoch at startup would distinguish allocation from snapshot loss.
* H03-R removes that initial edge dependency. Its delay_count==37 event
  allocates the epoch. Admission requires terminal count 10039, nonzero
  epoch, no exhaustion and released reset. See ~/TCFP-H03/profiles/H03-R/changes.diff
  and results/{cone,origins,conetest}.log under H03. The signed cone links
  admission to RX and parser. The historical timed-clock functional timer
  simulation reached epochs 1 and 2. It does not demonstrate admission on silicon.
* Conditional suppression experimentally isolated. tools/matrix drives
  434 clocks per serial bit using Icarus, PLLE2 bypassed, reset stretch
  accelerated. Check results/matrix.log. Normal H03-R responds. Forcing
  epoch zero leaves H02 responsive but H03-R silent. Reverting RX reset
  alone restores two decoded bytes but no TX. Reverting parser qualification
  alone yields no decoded bytes. Reverting both restores 04010000 and M
  launch. The M check observes the leading bytes only. This establishes two
  individually sufficient blockers under the injected condition. It does
  not establish that delay, epoch or admission failed on the original board.
* A persistent cable, baud, runner or constraint mismatch is disfavored by
  successful H02 recovery on the same FTDI interface and matching XDC.
  A transient OS/USB delivery issue or failed pad path is still possible.
  Both runners use binary 115200 8N1, no flow control, no deliberate DTR/RTS
  pulses, a 2 ms stale check and a 650 ms deadline. Same protocol does not
  establish the physical TX pad switched. To separate transport from admission
  requires independent simultaneous observation of synchronized RX, admitted,
  parser state and TX start. No historical ILA trace exists here. A different
  debug placement cannot retroactively establish these signals. No debug load
  attempted. Continued silence on the new profile is a hard stop.
* H04-R preserves H02 RX, reset, clock, tile array and datapath. Only timer
  and parser change. See profiles/H04-R/changes.diff. The status word adds
  observability even under forced epoch failure. simulation/session.sv checks
  the actual byte serializer launch, pre-ready rejection, reset interrupting
  M, partial command reset and a complete signature when unusable. Full wire
  prefix and M bit decoding use tools/rwire. No analog or SDF model.

SAT checks in formal/ apply to disposable instrumented copies of the actual
timer. Ten transitions from initial reset and three local transitions with
unspecified state subject to declaration initializers. No solver certificate
or new Lean proof. Progress to 10039 is tested by running the real counter,
with the recurrence checked separately. Legal, serialized host requests only.
No claim of arbitrary malformed stream recovery or general ISA equivalence.
