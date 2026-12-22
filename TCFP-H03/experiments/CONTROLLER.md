# Read-only H02 controller ledger

Use analysis/ledger.py on experiments/pipeline.csv, sampled from frozen H02 via tools/pipeline. All offsets describe rising-edge inputs before updates, half a cycle after the corresponding H01 falling sample. No inclusive extra clock. The pipeline logger initially raced a testbench blocking assignment to last_run and omitted some F rows. first.csv and first.vh retain that failed diagnostic. The replacement observes the timer's registered prev. It matches the independently sampled H02 B/I/S/P/D/F trace. Paired marker and cycle checks use results/pipe2.log. Labels below refer to paths in H02's sources list.

    u_cmd  B → PR_LAUNCH → PR_FETCH → PR_DECODE → PR_WAIT ─D─→ next launch or F
    array  I IDLE → COUPLE → RUN ─all receipts─→ CHECK → DONE at D → IDLE
    tiles  S snapshot → WAVE_MUL → CAP → SAT → SHAPE_MUL → SAT
           → ALU → optional MUL or divider wait → ACCUM → CONVERGE
           → repeat for next local iteration or pulse P committing all selected lanes

The sample contract uses one descriptor, maximum one global step, all four participants and no overlapping host service. On I the array captures the start. At +1 four coupling units capture the pre-step toroidal phase grid. Opposite taps alias on each axis but both weights still count. +2 primes, +3 captures a product, +4 to +7 accumulate four ordered taps through the registered product path. +8 observes coupling done. +9 broadcasts step_start to four independent tiles. See tcfp_toroidal_array.v:106–116,145–267, tcfp_coupling_unit.v:103–150, tcfp_core_tile.v:54–90. The coupling unit uses a signed saturated adder at each tap. Legacy tap truncation clears low 12 operand bits, the enabled branch uses its selected source transform. No reassociation is justified by the grid size.

For one-iteration add at +9 tile input and selectors latch. +10…14 traverse the wave and shaping stages even when features are inactive. +15 selects ALU, +16 accumulates, +17 checks convergence, +18 tile_state consumes core_done. +19 checks the updated step count and convergence. +20 PR_WAIT consumes array_done and observes committed state. Thus 9 + 9 + 2 = 20 elapsed clocks. Multiply adds one ALU pipeline stage, commit +19 and D +21. See H01 tcfp_iterative_core.v:532–694. Full signed Q16.16 products floor by arithmetic shift before clipping. The half product retains raw −1 and 0. The divider handles signed zero-denominator and tag-dependent denominator processing as in the frozen C++ model. The maximum participant time governs D. In the sampled 4,306 instructions, opcode 4 with one iteration took 72, with two 132. Two one-iteration cases had first commit +21 and last +70. This corpus does not isolate a general 60-clock operand penalty. Receipt skew overlaps the slowest tile. No local done authorizes partial retirement.

The array can accept again after DONE returns to IDLE. Actual PR_WAIT advances program index at D. D+1 selects RAM address, D+2 registers RAM data, D+3 decodes, D+4 issues. Initial B to I is three, final D to F one. F queues the descriptor response. Digital parser transport, M and readout are outside I to D. See tcfp_cmd_interface.v:647–698,1123–1150,1601. The single-iteration isolated add initiation interval is 24. Single command and adjacent-issue costs differ.

|Program|Sum of D−I|Gaps|I to final D|B to F|
|---|---:|---:|---:|---:|
|Add, subtract or direction|20|0|20|24|
|Product or half|21|0|21|25|
|Division samples|72 or 132|0|72 or 132|76 or 136|
|Broadcast|40|4|44|48|
|Short prefix|61|8|69|73|
|Column or row|122|20|142|146|
|256 three-word passes|15616|3068|18684|18688|

The 768-command stream costs 24.328125 clocks per command including 767 gaps. It evolves one grid. H01.vertical, horizontal, forget, short, halves and budget in ~/TCFP-H01/formal/H01.lean concern the reduced recurrence and fixed schedule. Forgetting after two masked passes does not authorize skipping the second pass or deleting later repeated instructions. New commands may read all neighboring phases and their own earlier destination. No command commutation or independent tile scheduler assumed.

## Experiment C1 · retirement address selection

First choice for a digital trial is to register the next address directly on nonfinal D and enter FETCH, replacing the next LAUNCH only when retirement occurred. Both ordinary and repeat paths need the exact old index rule. Preserve the initial launch, final drain, data RAM cycle, PR_DECODE, complete barrier and every instruction. Under this RAM interface and registered decode, D address selection permits earliest I at D+3. This saves at most N−1 intervals, 5 of 142 and 767 of 18684. It cannot change the isolated 20. Require identical packets, configuration, all 16 lanes at every retirement, exact number of steps, exact issue ages and complete pulses. Reject any difference, extra issue or timeout. Rollback retains R. A faster conditional wave/shape bypass could save more but would need distinct arithmetic, sine phase and local convergence proofs. Combining RUN and CHECK hazards on final count and convergence are higher risk. No speculative operand reads, unverified masking, or barrier deletion.

The shared admission/address pattern might inform P1 scheduling. Four-way mask timing and aliasing do not scale directly. A 49-input completion tree, fanout, floorplan, signed saturation order and stronger stutter proofs would all require fresh review. No P1 change.
