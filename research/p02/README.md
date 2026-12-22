# P02 · Timing closure and pipelined event propagation

**Both registered out-of-context designs met the original clocks. The pipeline missed the cycle-retention and CPU objectives.** Keep the experimental RTL for digital research. Defer physical bring-up. Neither wide bus has an implemented board interface.

[TR-016](../../docs/pdf/TR-016.pdf) · [Criteria](plan.md) · [Forensics and design](design.md) · [Tests and proof boundaries](verification.md) · [Performance](performance.md) · [Activity and resources](plots.svg) · [Time and I/O](service.svg) · [Gate ledger](gates.md) · [Limitations](limits.md) · [Reproduce](../../hardware/p02/README.md)

## Which implementation passed?

Vivado 2025.2, max and min at slow and fast corners, one clock. Time columns are ns. LUT and FF counts include ingress, observation and debug registers. All listed profiles used zero DSP and block RAM. Follow the links for route and timing reports. B1 retained P01 arithmetic, B2 split the ordered clips and commit, FIXED evaluates all sites for a fixed number of rounds.

|Side / implementation|Period|Setup|Hold|LUT / FF|Fully routed nets|
|---|---:|---:|---:|---:|---:|
|[2 B1 selected](b12/timing.rpt)|20|2.625|0.158|655 / 602|1051|
|[2 B2](b22/timing.rpt)|20|2.843|0.143|959 / 866|1626|
|[2 FIXED](f2/timing.rpt)|20|3.770|0.146|706 / 595|1227|
|[7 B2 first](b27/timing.rpt)|11.765|−0.187|0.142|11859 / 9956|18694|
|[7 B2 selected](alt7/timing.rpt)|11.765|0.022|0.142|11861 / 9956|18696|

The small xc7a35tcpg236-1 needs only B1. B2 increased internal setup slack from 6.043 to 8.493 ns but adds two clocks per propagation step. On xc7a200tfbg484-1 the original P01 arithmetic-to-pending deficit was 2.542 ns. B2's first route reached +0.147 ns internally. The new bottleneck was the client reset tree, including the reset pin of site 31 phase bit zero. The first route failed at 173 endpoints with TNS −9.368 ns. One post-route AggressiveExplore pass and route_design -preserve closed the same constraints. No slower clock was used. All passing routes have zero TNS and THS.

The [selected worst setup path](alt7/paths.csv) starts at synchronous rst and ends at site 21 bias bit 11 enable. Routing accounts for 5.049 of its 5.545 ns. The [internal worst path](alt7/reg_max.rpt) runs from registered request data bit 989 to site 10 phase bit 1 reset with 0.222 ns slack. A 22 ps external margin on one route offers little assurance for an integrated design. The first and optimized routes share placement ancestry. They are not independent samples.

## Timing boundary

The shell implements both banks. The peer beyond them must meet the falling-edge [contract](plan.md). No asynchronous pins, false or multicycle paths. The external client, clock tree beyond the core and board wiring remain unqualified. TIMING-18 reports missing edge delays. The exported [constraints](alt7/actual.xdc) cover only the specified client edge. There is no rising-edge data transfer at the outer interface. Timing checks report zero missing input/output delays and unconstrained internal endpoints. In [the initial path query](alt7/io.txt), reset paths crowded out other starts. Repeating on remaining starts verified [all 1681 inputs](alt7/starts.txt) at min and max, and both queries covered all 1785 outputs. The [small design](b12/io.txt) covers all 151 inputs and 165 outputs. CFGBVS-1 is unresolved board voltage configuration. No critical DRC or second clock domain was found. This qualification covers registered cores under that peer contract only.

## Decision

The 16-version signed stream takes 281 service clocks, projecting to 3305.965 ns against 1230.125 ns measured CPU. Even free transport leaves a 2.69× deficit. A full-rate sink would have to absorb 1587 response bits per take on the wide link. Stalls only increase service time. Serial framing would add cost. The fixed sweep wins on clocks in every matched case against the selected engines. Only its small profile was routed. Preserve the selective-event findings without inferring hardware or energy superiority. Before any new physical proposal, demonstrate a real clocked client and reset source, account for backpressure, and compare a large routed sweep at equivalent service. No follow-on authorized.

A [fresh B1 build](repeat2/timing.rpt) from the isolated implementation export reproduced 2.625/0.158 ns setup/hold, 655 LUT, 602 FF and 1,051 routed nets. Larger independent placement variability remains unmeasured. The experiment budget allowed one small repeat. The larger boundary-only and conventional implementations were simulated only. The B2 path improvement on the large device is therefore measured relative to P01 with both boundary and pipeline changes.

**Timing simulation coverage.** Both profiles passed post-synthesis and post-route functional replay. SDF replay finished all 999 cases on side two. On side seven it emitted 12 matching transactions before the five-minute limit. [Pilot details](verification.md). Full large timing replay remains open.
