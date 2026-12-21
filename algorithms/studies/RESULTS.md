# Capability and cost on the frozen 7×7 machine

Raw programs and data are in ../fixtures under the family names below.
cases.py is the independent reference and packet builder. The common domain
for the measured cases is signed raw Q16.16 integers from −4096 to 4096,
seed 60602, sixteen grids per family. Each initial grid has 49 four-word
states, or 784 bytes. Site addresses add 49 bytes to the load packet.
The host supplies config, input and program and reads all lanes. No host
iteration or inverse is hidden in a launch. All programs use the same
49-way barrier. They reuse the phase for the evolving value, field for
a coefficient or mask, coupling for neighbor scratch and bias for data.
Not every instruction preserves field. Scratch must never be counted as
a second persistent arbitrary vector. For actual loads use the fixtures,
including nonzero initial phases where specified.

The following bounds are for the listed schedules. A round of masking,
copy and add advances influence by at most one predecessor. Selecting a
single full-scale neighbor yields an exact permutation before clipping.
Maps below use signed saturating add S and floor-scaled multiplication.
Only unsaturated, exactly representable subdomains justify ordinary linear
algebra. Valid control flow depends on program length and repeat count,
never on an error tolerance.

|Family|Program, initialization and invariant|Reference and scope|
|---|---|---|
|row|44a 42b 4c8 ×7, unit west, clear column six. After j rounds the first j columns are correct. Other.transposeStep exchanges row and column indices. Arbitrary initial phase.|Ordered left scan, 42 additions. The last column gives seven row reductions. Saturation is left-associated. Lean and full symbolic external outputs.|
|reverse|Same triple ×7, unit south, clear row zero. After j rounds the bottom j rows equal suffix sums.|Seven backward scans, 42 additions. Same cut argument with reversed labels. Tested.|
|segment|Same triple ×7, unit north, zero fields in rows two and six. Each zero creates a new base one row later, including row zero after wrap.|Two independent scans of lengths three and four per column, 35 additions. Four rounds suffice by distance, seven measured. Tested.|
|broadcast|401 ×7, unit north. Start at zero and inject seven top-row biases. After j launches exactly the first j rows contain their column's source for j ≤ 7.|Replicate seven words down seven rows. Row six is missing before launch seven for nonzero sources. An eighth injects again at the top. Lean and full symbolic external outputs.|
|filter|442 ×3, unit field and east weight, zero bias. At depth j the periodic kernel is the jth binomial row, by Pascal's recurrence. Bound 8×4096 raw after three steps.|Direct circular taps 1,3,3,1 on offsets 0 to 3. A finite stencil, not zero padding. Tested.|
|triangular|Triple ×7, north and half-scale field except zero on row six. Row zero equals bias. Each subsequent row adds floor(previous/2). Bound 8192 raw.|Direct forward substitution with arithmetic floor at each row. Each floor loses less than one raw unit, with error multiplied by 1/2 thereafter, giving less than two units total versus ideal. Negative odd values preclude arbitrary exact rational solving. Tested.|
|polynomial|442 ×4, zero phase and neighbor weights. Per-site coefficient a in {−2,−1,0,1,2}. Each step maps x to ax+b. After four steps the absolute raw value is bounded by 15×4096.|Direct b(1+a+a²+a³), compared against four Horner updates, including a=1 without division. Tested.|

## Other possibilities and exclusions

* A reduction is already present at the scan endpoint. Adjacent exclusive
  prefixes can be selected from previous rows with a zero boundary on the
  host. This is a different readout convention. Subtracting saturated
  prefixes does not recover a general range sum. For example, two consecutive
  INT_MAX prefixes can hide a positive increment.
* A summed-area table needs the intermediate column totals as the next
  immutable local biases, a west direction and a new mask. The tested
  schedule never writes those totals into bias. Two invocations with a
  host reload are possible in the safe domain (49×4096 fits). No native
  one-program result or performance measurement is claimed.
* The masked scan shift is nilpotent in ideal arithmetic because each
  surviving path advances one row and none crosses the cut. Powers below
  seven retain a path. The word-level argument instead uses cut and link
  and is valid through clipping. Arbitrary nonlinear DAG selection or
  min-plus shortest paths were not demonstrated. The verified operations
  give no general per-site compare-and-branch template.

## Costs

The triple programs launch 21 commands in 507 clocks and exchange 949
request and 792 response bytes. Broadcast takes 7 launches / 164 clocks,
filter 3 / 71, polynomial 4 / 96, each with 941 and 792 bytes. See
../results/algvl.csv. These are spans from first issue to done. At the
constraint period they project to 5.965, 1.929, 0.835 and 1.129 microseconds.
The prefix expands to 1029 tile operations. A direct ordered CPU scan
needs 42 adds and copies the first row. The serial prefix link alone
transfers 1741 bytes. At 109 clocks per bit and 10 bits per byte the sum
of the two directional wire times is 1,897,690 clocks (about 22.33 ms).
Overlap, gaps, host overhead and program reuse change elapsed latency.

../results/cpu.csv measures 31 blocks of 100 batches with a steady clock.
Historical medians in ns/grid were 2225.84 direct and 3302.22 recurrent
on all 1000 evaluation grids. On 388 safe grids they were 960.60 direct
and 395.83 doubling with wide intermediates. The latter cannot reproduce
ordered clipping in general. The old host run was highly variable, with
the direct full set spanning 107.85 to 10699.92 ns/grid. The old Verilator
logs record 30.51 seconds for the 1052-case corpus, 3.37 seconds for 112
additional cases and 6.98 seconds for one serial simulation. These are
simulator times. No measured FPGA speedup or end-to-end latency follows.
