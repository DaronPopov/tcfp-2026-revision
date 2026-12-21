# Sampled-edge contract

Clock zero is the accepted start edge, observed after nonblocking updates. rtl/top/tcfp_toroidal_array.v lines 107–127 and 211–269, rtl/core/tcfp_core_tile.v and the pipeline in rtl/core/tcfp_iterative_core.v are the source. Hold controls through done. Reset wins, cancels launches and clears architectural results. A busy start is ignored. DONE lasts one clock. A start on the edge returning from DONE is ignored.

| Relative edge | Observable event |
|---|---|
| 0 | COUPLE, busy, MAC start asserted |
| 1 | MAC accepts registered snapshot |
| 2–5 | issue N,S,E,W |
| 4–7 | ordered accumulation, MAC completion at 7 |
| 8 | RUN, tile start asserted |
| 9 | local launch and injected operands |
| 9 + local duration | tile done pulse |
| 10 + local duration | that tile commits and its sticky bit is recorded |
| 11 + maximum local duration | CHECK decision visible as DONE or next COUPLE |

Each local iteration costs 8 clocks for add, subtract and pass, 9 for multiply, 11 or 60 for zero/nonzero shaped division. The waveform operands, product and capture are at local offsets +3,+4,+5. Divider start is +7, divider done +8 or +57. Durations sum across iterations before taking the maximum across tiles. Core results are computed privately at iteration entry, with release on the scheduled edge. The simulator exposes events, not all intermediate combinational nets. During a mixed run early commits are visible to readback and cannot feed a new coupling until the last commit. The limit is inclusive after increment, so zero and one both permit one step. At the qualified period, modeled PASS and mixed DIV rates are 1e9/(11.765×19) and 1e9/(11.765×71) grid steps/s.

NER-04 retains this schedule. 401 costs 19 clocks and 442 costs 20. The prior composed iteration used 20+19+19 clocks. Start signal to final done for n program launches costs sum of array durations + 5n − 4. No bypass was taken through the shared pipeline. A fast SUB specialization would need separate commit and convergence alignment and was deferred given the 19-cycle result. The sticky mask can complete with asymmetric divider latency. Snapshot registers continuously sample, but the MAC only latches on its start, after the last prior commit.
