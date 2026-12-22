# P04 · Does selective propagation save energy?

**Keep the conventional early-stop implementation for this monitor.** P03 reduced modeled dynamic watts on terminal edits, yet used more dynamic and total energy to finish the same stream. With equally paced arrivals there was a small modeled saving. Neither 10% objective passed. Defer a power redesign and physical qualification.

[TR-018](../../docs/pdf/TR-018.pdf) · [Editable source](../../docs/publications/TR-018.tex) · [Frozen plan](plan.md) · [Audit](audit.md) · [Gates](gates.md) · [Offline guide](../../hardware/p04/README.md)

## Complete work

Vivado 2025.2 estimates on the same routed Boolean producer, selected dependency engine, consumer and debug interface. Typical process, fixed 25 °C junction. Each entry uses summed energy over the same number of correct responses including initialization. Pairs below give event then early stop. Percentages give the premium for event execution. No board or CPU energy was measured.

|Size and population|Responses per design|Clocks|Dynamic nJ/response|Total nJ/response|Dynamic premium|Total premium|
|---|---:|---:|---:|---:|---:|---:|
|2×2 terminal edits|99|591 / 495|0.0760 / 0.0744|8.235 / 6.908|2.22%|19.21%|
|2×2 all|1,089|7,146 / 6,082|0.0879 / 0.0821|9.056 / 7.715|7.04%|17.38%|
|7×7 terminal edits|99|591 / 495|0.6532 / 0.6402|9.187 / 7.788|2.03%|17.97%|
|7×7 all|1,089|8,512 / 7,464|0.8777 / 0.8446|12.051 / 10.642|3.92%|13.24%|

The event design evaluated 89.56% fewer tiles in the large aggregate. It still enabled the same 15,396 application writes. Its clock stayed active. The event design spent more modeled total energy on all 33 large W1 histories. In the small stable case the total difference was under 0.01%. Treat that as unresolved.

![Pooled and individual regime costs](regimes.svg)

## Sparse terminal edits, 7×7 seed 311

|Engine|Clocks|Time ns|Dynamic mW|Total mW|Dynamic nJ/stream|Total nJ/stream|
|---|---:|---:|---:|---:|---:|---:|
|Event|197|2317.705|9.285|130.789|21.520|303.130|
|Early stop|165|1941.225|10.864|132.368|21.089|256.956|
|Fixed length, secondary|357|4200.105|8.850|130.353|37.171|547.496|

Relative to early stop, P03 had to reduce either average category by more than 16.244% to save energy in that category. Its dynamic saving was 14.53%. A further 0.186 mW dynamic reduction would reach parity under unchanged timing. Total parity would require removing about 19.92 mW, more than all its modeled dynamic power. The clock alone accounts for 7.281 / 7.314 mW respectively. The event design saves about 2.25 nJ in combined logic and signals but spends about 2.68 nJ extra on clocks. Static exposure explains about 45.74 nJ of the 46.17 nJ total gap. These are category estimates. Shared routing prevents unique attribution to the dirty, recovery and completion logic.

![Power, energy and cadence](balance.svg)

## When the horizon is fixed

W2 offered a frame every 20 clocks, including the last idle tail. Every frame drained before its next slot. At 7×7 the 660-clock horizon gave 7.727 / 8.014 mW dynamic, 129.231 / 129.518 mW total, and 30.408 / 30.476 nJ total per response. The event saving was 3.58% dynamic and 0.22% total. Timed activity yielded 3.92% and 0.24%. At 2×2 the corresponding functional savings were 2.48% and 0.015%. These small modeled differences do not justify claims about physical ordering. Only seed 311 was paced.

W3 measured identical modeled clocked idle within each pair, 68.626 mW on the small part and 128.568 mW on the large part. For an illustrative burst-and-wait model with H at least 2317.705 ns, add 0.128568 × H nJ to the large W1 above-idle terms of 5.148 and 7.377 nJ. This gives a fixed gap of about 2.23 nJ favoring event, diluted as H grows. The active burst is identical to W1 here, with idle appended. The W2 row uses its own full activity. A stalled sink extends both W1 windows by 68 clocks to 265 and 233. The resulting event total premium is 12.83%. Excluding initialization instead gives 192 and 160 clocks and an 18.52% premium. Idle subtraction is a conditional comparison with the same configured baseline, never a physical rail estimate.

![Service and activity by case](work.svg)

## Decision

The strongest evidence for selectivity is lower modeled nonclock dynamic activity at fixed work. The strongest evidence against it is the elapsed-time cost even for terminal edits. A clocked fixed cadence mitigates the penalty but offers too little modeled total gain to justify a board campaign. No evidence supports a CPU energy claim, generalization to signed dataflow, or battery-life estimate. Preserve the designs and defer further work unless an actual upstream cadence, calibrated rail boundary and independently useful measurement objective emerge. No P05 or H06 initiated.

[All estimates](windows.csv) · [Paired break-even](pairs.csv) · [Distributions](regimes.csv) · [Rate checks](coverage.csv) · [Job ledger](jobs.csv)
