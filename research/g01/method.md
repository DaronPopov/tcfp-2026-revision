# Measurement boundary and source map

This is a digital out-of-context comparison. The [prospective screens](plan.md) use separate E and N denominators. Arithmetic, notification, transport, placement and activity are distinct. Reaching more cells cannot silently earn additional results.

## Implementation

[Profiles](profiles.tar.gz) bind the graph, packed constants, scalar core, generated wrapper and bench with per-profile SHA-256. ID starts with E or N, then shape S4, H6, S8 or H8, then side 2, 7 or 8. A build adds event or early in front. Only early sets FIX in [route.tcl](../../hardware/g01/route.tcl). Examples include eventNS47 and earlyNH87. Both engines take complete signed frames at the same port width. The consumer computes final column ANDs inside the timed boundary. Optional debug ports stay present. The same reset, launch and release protocol applies. No timing exceptions. No host scheduling. See [the refinement argument](refinement.md).

Vivado 2025.2 build 6299465, default implementation strategy, two threads. The 20 ns profile uses xc7a35tcpg236-1, 11.765 ns uses xc7a200tfbg484-1. Both input and output delays are 0 min, 1 ns max relative to the falling peer. Internal logic uses rising edges. [Timing audit](../../hardware/p03/timing.py) requires min/max at slow and fast corners, complete routable nets, zero endpoint violations and no missing internal constraints. [Physical audit](../../hardware/g01/physical.py) checks the actual XDC and selected reports. Input paths cover 41 of 45 and 356 of 405 nonclock ports respectively. Even threshold 10 gives the same classification for each adjacent pair 2d and 2d+1, including negatives. Only bit zero of each sample is unused. Output checks cover 47 of 47 and 322 of 322. The single sys to sys interaction is clean. No CDC pairs.

All global setup maxima terminate at ready from occupancy or reset release. Internal bottlenecks are different. The register-to-register reports sample rule, epoch, pending, global sweep stop, reset and source paths. Reported logic and net portions include the implementation's resources. The placement table measures slice-index separation of state flops. This is distinct from both the drawn coordinates and conductor length. The additional STA sweep selects the worst path for each state-source/destination-pin pair before filtering to active endpoints. A path can traverse reduction or control logic and be shared among several labelled arcs. A repeated port pair cannot establish independent wiring. Even non-neighbors may have control paths. PIP and node counts use unique routed device objects across all nets to avoid summing aliased hierarchical segments. Neither these counts nor slack supplies a new Fmax.

TIMING-18 flags the unused I/O peer edge. CFGBVS-1 retains the missing board voltage properties. Route 35-198 and Timing 38-242 flag absent partition pin locations and clock infrastructure. Those warnings limit OOC interpretation. This experiment sets no board properties. A completed routing report cannot qualify system insertion delay, connector loads, pad constraints, startup or a board. No physical measurement is included. The 64-site screen uses Yosys synth_xilinx, family xc7, flattened without pads or clock buffers. Its LUT primitive count differs from Vivado slice LUTs. The 196-site study stops at graphs.

## Activity

The [adapter](../../hardware/g01/adapt.py) regenerates drivers from [P04](../../hardware/p04/README.md) into a new scratch directory. Only the G01 top and state names, scoreboards, service table paths and extra loss sensitivities change. The bench reads graph-specific expectations and complete raw samples. Responses come from the actual routed design. XSim monitors signed threshold deltas, busy length, status, required map, epoch, interlock, stalls, pending and publication. Each index hashes raw SAIF, normalized SAIF, ordered requests and replies. Post-route logs are compared with the matching RTL telemetry. The delay variant uses the exact timed.sdf and vendor tool-controlled selection. Check successful annotation in the capture log. This tests a sample of delays. No independent arc coverage or full min/max simulation is asserted.

AMD documents [recursive SAIF capture](https://docs.amd.com/r/2025.2-English/ug900-vivado-logic-simulation/Generating-SAIF-Dumping), [instance-prefix removal](https://docs.amd.com/r/2025.2-English/ug835-vivado-tcl-commands/read_saif) and [power and XPE reports](https://docs.amd.com/r/2025.2-English/ug835-vivado-tcl-commands/report_power). The batch also queries installed Vivado help. P04 names.py changes escaped NET delimiters only and checks unchanged activity records. Read tb/dut into the matching routed checkpoint. A deliberately invalid strip path must match under 10%. The benchmark requires full Vivado design-net-name match, simulation origin for nonclock nonconstant segments, clock and handshake rate checks, and no disagreement or X/Z on independently matched names. Report alias-only segments separately. Logical pins can collapse into mapped logic. Attribution to a specific deleted or merged port cannot be reconstructed from a name-match percentage.

## Time and energy

The XSim logs identify 2025.2 build 6299465. The raw SAIF headers retain the simulator-produced VERSION string 2020.2. The XSim logs and command lines identify the executable used. The simulator waits 150.001 ns and prepares five clocks before each independent job. The first large W1 opens at 208825 ps, one ps before boundary drive. Low/high times are 5883/5882 ps or 10000/10000 ps. Clock transitions must equal 2C for C periods, with reset low, valid and response each toggling twice per observed result. Immediate W1 includes init, 32 updates and every take. Take goes low one ps beyond the end so there are 65 transitions. No physical reset energy is inferred. W1 warm excludes the five-clock initialization, and the stalled case retains the original global-index pattern. Both are leaf311 substudies. W2 offers the same 33 requests every 20 clocks including tail idle, horizon 660 clocks. W3 begins with the prior take falling and contains 200 clocked configured idle periods, zero results. No energy per idle result. The W2 and W3 cases use their own traces. Additional loss seeds ensure delay and temperature checks on all three primary cyclic histories.

At typical process and fixed junction 25 °C, the P04 parser uses XPE supply voltages times activity and quiescent currents, checks total rail power, and compares dynamic, static, total, clock, logic and signals with rounded text reports. Category breakdown is disjoint only at that reporting level. Dynamic plus static is checked within the parent tolerance. Reported total is used directly. The default vectorless control, ambient solve and 60 °C sensitivities never enter primary W1. The signal rate in million transitions per second is TC × 10⁶ divided by duration in ps. Changing units, duration, period, result count or clock transition count must fail validation.

Energy in nJ equals watts times duration in ns. Over a population, divide summed energy by summed observations and use duration-weighted mean power. Every primary history contributes 33 complete responses, or 32 post-init updates. Charging initialization to the latter multiplies cost per update by 33/32 with no change in the paired ratio. Total break-even power ratio equals reference duration divided by candidate duration. An [independent decimal calculation](../../hardware/g01/screen_check.py) rebuilds the 22 screen rows directly from the W1 labels and measured window lengths. The adverse ratio adds 5% of candidate dynamic energy and subtracts 5% of reference dynamic energy, retaining each static contribution. These perturbations stress model dependence. They do not represent instrument confidence intervals. Energy transfer to CPU, rails, cooling or host I/O is outside scope.

## Observed mapping

The first STA export left two unsupported property names as NA. The installed report_property output identified DATAPATH_LOGIC_DELAY and DATAPATH_NET_DELAY. The [corrected sweep](../../hardware/g01/links.tcl) obtained both fields and matched all 19,758 earlier start/end/delay/slack tuples. Both exports are in [routes.tar.gz](routes.tar.gz). The 5,900 active port/endpoint queries include aliases, both target types and both algorithms. Each resolved a path. Early-stop pending paths may traverse the shared stop decision. They are not evidence of dedicated messages.

|7×7 event|Unique PIPs|Unique nodes|Routable nets|Mean slice index L1|Max state → state ns|Max state → pending ns|
|---|---:|---:|---:|---:|---:|---:|
|E-S4|10,399|11,255|794|2.87|3.310|5.602|
|N-S4|10,609|11,514|834|2.94|3.263|5.376|
|N-H6|13,526|14,558|946|4.65|4.221|7.029|
|N-S8|15,479|16,604|1,038|6.24|5.151|6.647|
|N-H8|14,910|16,004|1,010|4.37|4.792|6.726|

The means weight active incidences in the union of the two masks. The timing columns select the largest reported data delay of the worst-slack paths for those ordered site pairs. For example, the new H8 port 6 reaches 49 pending endpoints. Its maximum reported data delay is 6.391 ns. H6's worst register path instead starts at a frame bit and reaches pending in 7.847 ns, 6.680 ns in routing. Each design has 12 control sets. The largest reported nonclock fanout on side seven ranges from 231 to 235. No implementation reported a congestion window above level 5 or a congested router region. The maximum primary peak RSS reported by GNU time was 2,380,116 KiB for implementation, 782,900 KiB for simulation and 1,961,592 KiB for power. The second path audit peaked at 2,764,204 KiB. RSS is a process metric. The drivers separately restrict virtual memory.

[Placement](placement.csv.gz) · [Endpoint delay and slice distances](link_delay.csv) · [Routed object counts](fabric.csv) · [Register and I/O paths](paths.csv) · [Resources, setup and hold](routes.csv)

## Activity denominators

The 20 primary designs each have 37 functional activity windows and 12 delay windows. The 980 captures comprise 660 full held-out functional runs, 80 related functional controls, 160 delay runs and 80 related delay controls. The latter reuse samples. Inside the markers there are 23,740 functional replies and 7,240 delay replies. The [pin transcripts](pins.csv) also contain the setup initializations outside warm and idle markers. The 160 further estimates are one default vectorless control, one ambient replay and six hot replays per design. Thus [windows.csv](windows.csv) has 1,140 rows, including 20 vectorless rows with the reference singleton duration assigned only for illustration. All 1,120 activity-based reports returned High model confidence and full design-net-name match. Default reports returned Medium. These labels are tool diagnostics.

|Evidence summed over captures|Functional|Delay|
|---|---:|---:|
|Design nets matched, with multiplicity across captures|718,281|232,956|
|Simulated hierarchical segments|1,579,974|512,424|
|Clock / constant segments|21,090 / 21,830|6,840 / 7,080|
|Other origins|0|0|
|Same-name rates independently matched|1,503,199|487,524|
|Simulation-origin segments without a same-name audit|76,775|24,900|
|Differing rates or mapped X/Z in audited names|0|0|

This table excludes repeated temperature analyses. The [simulation naming audit](annotation.csv) counts 1,241,562 unmatched simulation names across the 980 traces and no unmatched design names. There are 34,349 raw X/Z entries. Every one is high impedance for its entire interval, with no transitions. The groups include internal aliases of bias, move and reach. None is a same-name simulated segment. Every tile hierarchy has simulated segments and same-name observations. The [per-bit check](../../hardware/g01/switching.py) independently recovers each functional window's transitions for samples, delta, pending, move, notify, exposed and trip. [Bus totals](bus.csv) and [direct rate checks](coverage.csv) serve different purposes. Names that merge during synthesis cannot establish separate capacitance for a port.

The separate [paced loss study](pace.csv) uses the same validated eight large native checkpoints, three histories and 20-clock slots as the primary W2 schedule. Its first audit tried to open a delay trace for a functional-only run. After restricting that sub-study to its actual scope, the driver revalidated all functional traces and then ran the power reports. Its results are a post-screen sensitivity test. There is no delay-based qualification for this extra window.

## Power by hierarchy

[parts.csv](parts.csv) visits each XPE LOGIC record once. The engine and remaining top-level logic each have a sys row for unclocked cells, an ff row for the clocked group and, on the larger part, a separate high-fanout group. The cell and signal fields are in mW. This is the tool's actual hierarchy after optimization. A high-fanout row may contain several cell kinds. Signal power includes routes, with no independent per-port wire attribution. Rounding residuals remain visible. The inclusive human-readable top row must never be added to its child. Static and clock estimates stay global.

For example, functional loss311 event N-S4 has 2.491 mW assigned to engine cells and signals, 0.183 mW at the rest of the top, 5.338 mW clock and 0.003 mW residual. N-S8 has 3.957, 0.263, 5.394 and 0.001 mW respectively. The engine increase dominates the extra dynamic power. Across the primary XPE files, Vccint and Vccbram use the modeled 1.0 V values and Vccaux and Vccadc use 1.8 V. The retained settings use typical process, medium board and heatsink, 250 LFM and effective 2.5 °C/W on the large example. The fixed-junction analyses and the ambient solve are separate. There was no hardware or environmental change.

## Matched controls for area and active degree

First compare the historical event implementation with the G01 control that actually drives the geometry study. Each row below uses the original E masks, the integrated live contract and the [same two OOC periods](routes.csv). Slack is in ns. [Historical reports](anchors.txt) remain authoritative at their own revision.

|Side|Event implementation|LUT|FF|Setup|Hold|Singleton clocks|
|---|---|---:|---:|---:|---:|---:|
|2|P03|138|101|5.546|0.150|197|
|2|G01 E-S4|93|99|5.285|0.135|197|
|7|P03|1,269|650|0.974|0.130|197|
|7|G01 E-S4|595|559|1.668|0.098|197|

The side-seven scalar specialization removes 674 LUTs and 91 FF while losing 32 ps of hold margin. All four rows have zero DSP and BRAM. This is a baseline change with identical service clocks. G01 measures connectivity within the scalar design. The P04 values for the original design remain separate.

The side-seven **ranked-only** native comparison holds the active graph exactly fixed within each adjacent pair of rows. S4 and H6 share 98 active arcs, while S8 and H8 share 147 up to relabeling. The H6 extra 98 available arcs over S4 are present for cyclic mode in the same routed design, so the shared cost of supporting them remains even when a ranked session disables them. Across the pairs, 13 observations change and the answers cannot be pooled as one equivalent task.

|Native event|Available / ranked arcs|Clocks|Evaluations|Publications by arc|Dynamic nJ/reply|Total nJ/reply|
|---|---:|---:|---:|---:|---:|---:|
|S4|196 / 98|5,803|14,089|13,088|0.6171|11.0911|
|H6|294 / 98|5,803|14,089|13,088|0.6435|11.1174|
|S8|392 / 147|5,760|18,234|19,838|0.6581|11.0545|
|H8|392 / 147|5,760|18,234|19,838|0.6482|11.0446|

Read [wiring.csv](wiring.csv) and the event ranked rows of [pools.csv](pools.csv). In [windows.csv](windows.csv) select each corresponding net tag, the eight ranked case names, three held-out seeds and suffix _run, excluding hot variants. Divide summed nJ by 792 replies. For the same 98-edge active graph, H6 uses 169 more mapped event LUTs and increases modeled dynamic energy by 4.27%. The early counterpart uses 48 more LUTs and decreases dynamic energy from 0.6270 to 0.6050 nJ per reply at the same 5,131 clocks. This opposing sign shows why a constant energy cost per added port cannot be inferred. Total energy shifts by less than 0.25% in each direction. These descriptive subsets have no separate promotion criterion.
