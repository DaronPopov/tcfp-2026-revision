# Graph contract and proofs

[Protocol](plan.md) · [Generator](../../hardware/g01/graph.py) · [Receiver oracle](../../hardware/g01/oracle.py) · [Exact metrics](metrics.csv) · [Direction study](orientations.csv) · [Descriptor identities](catalog.csv) · [Serialized graphs](descriptors.tar.gz)

## What changes

Coordinates are column q increasing right and row r increasing down. Vertex r n + q stores one source and one derived Boolean value. A sender's port p arrives at pin p of its destination. A reciprocal port has the opposite offset. The two directed signals have independent identities. A value and same-edge publication strobe are visible to the receiver, whose pending register takes the logical OR of enabled strobes. Link delay is one synchronous update. The data is committed state. A pending evaluation samples that state on the following edge. Disabled links have no semantic cost and synthesis can remove their logic entirely.

|p|S4|H6|S8|H8|
|---|---|---|---|---|
|0|E|E|E|E|
|1|S|S|S|S|
|2|W|W|W|W|
|3|N|N|N|N|
|4|—|NE|SE|NE|
|5|—|SW|NE|SW|
|6|—|—|SW|SE|
|7|—|—|NW|NW|

The following sender views use array indices. The axial basis for H6 and H8 has a 60° angle, so SE has length √3 in unit-center spacing and H6 distance two. These are logical links.

~~~text
     S4             H6             S8             H8
     3              3 4          7 3 5          7 3 4
   2 · 0          2 · 0          2 · 0          2 · 0
     1            5 1            6 1 4          5 1 6

 7-square periodic examples
 (6,0) --0--> (0,0)       (6,0) --NE--> (0,6)
 (0,0) --3--> (0,6)       (0,0) --NW--> (6,6)
~~~

Periodic translations are (n,0) and (0,n). Each coordinate takes its own nonnegative residue. The open patch omits a crossing arc and retains the square index domain. A physical boundary is outside this model. The independent reconstruction inverts compass directions from the receiver, explicitly selecting first/last column and row. It checks IDs, flags, wrap, reverse port, multiplicity and absolute orientation. Reversibility is required only of available arcs. Sorted UTF-8 JSON has compact separators, lexical object keys, integers, arrays in ID and port order, and one terminal LF. SHA-256 includes that LF. Each arc is [sender, port, receiver, wraps, ranked, cyclic]. The final two bits select alternative static masks. Weights and latency default to one per arc. No absent port ever indexes a sentinel in RTL. Only complete periodic profiles are elaborated.

On side two S4 has two distinct neighbors with multiplicities 2,2. H6 has three with 2,2,2. S8 and H8 have three with 2,2,4. None has a self-loop. Pin identities survive logical accounting. Boolean OR is idempotent, so a duplicate contributes no new truth value. Removing one copy still changes the specified graph and potential pin activity. A signed sum of two unit taps is two.

## Active rules and equivalence

Track E preserves P03. In ranked sessions only E,S are enabled at senders with rank (q+r) mod n below n−1. In cyclic sessions only S is enabled. The extra pins are zero-masked at receivers. For every source history, projecting each descriptor onto active ordered triples gives the same edge relation and same sender enables. With equal initial state, equality of data, strobes, reduction, next pending and completion follows one clock at a time, including rejected inputs and stalls. Only E-S4 is routed. Different logic optimization on inactive ports is possible and observed in the separate Yosys screen.

Track N uses strict rank increase or the entire native cyclic graph. NE and SW preserve rank, so N-H6 ranked is exactly N-S4 ranked. The reverse cardinal links from rank zero to rank n−1 are legal in N, unlike E. S8 and H8 agree after relabeling. Their extra SE/NW ports can change answers. On side seven, a solitary source at 0 reaches 28 ranked N-S4 sites. H8 also reaches 48 directly. All native cyclic quotients are connected by E,S alone. A nonempty source set then exposes every site and trips every column. This makes the cyclic final observation identical across N, even though dependencies differ. E still has independent columns. The shared cyclic specification admits a global OR implementation. A radius advantage against a local schedule is no lower bound on such an implementation.

## Distance, span and graph cost

For the unbounded cardinal grid, ring k>0 has 4k sites on the L1 diamond. In axial coordinates H6 distance is max(|q|,|r|,|q+r|). Every step changes each coordinate in this triple by at most one. With opposite signs, cancel paired magnitudes using one diagonal until one coordinate vanishes. With the same sign take cardinal steps. This attains the bound. Six sides of length k counting one endpoint each give 6k sites. S8 and H8 achieve max(|q|,|r|) by pairing both coordinates until one vanishes, giving 8k sites. Summing rings from the center yields 1+2r(r+1), 1+3r(r+1), (2r+1)² respectively. [Finite checks](../../formal/g01/finite.py) enumerate ideal balls through radius 32. On the six rotations of (1,1) by (q,r) ↦ (−r,q+r), H8 at side seven takes 1,2,2,1,2,2 steps. H6 takes two in every direction. The added pair breaks the axial symmetry.

[All-pairs evaluation](../../hardware/g01/metrics.py) checks heap traversal against independent matrix elimination. Histograms use value:frequency. Distances and mean exclude self and unreachable ordered pairs. Diameter and eccentricity are finite-reach maxima, missing pairs are explicit. Balls and forward cones include the center. A backward cone uses the transposed relation. For reciprocal graphs the two coincide. Strong components use mutual reachability. Shortest paths count equal-cost labelled alternatives. The peak load proxy counts origins for which an ordered endpoint pair lies on the shortest-path DAG, with parallel occurrences counted. It is neither traffic nor route utilization. The two cuts count all directed arcs crossing the first floor(n²/2) IDs in row and column order. Their minimum upper-bounds the minimum balanced cut. Drawn L1 sums unwrapped index differences between actual endpoints, so wrap lines can be long. Only routed reports support physical claims.

|7×7 available graph|Arcs|Diameter|Mean|Mean ball size from radius 0|
|---|---:|---:|---:|---|
|S4|196|6|3.500|1 5 13 25 37 45 49|
|H6|294|4|2.750|1 7 19 37 49|
|S8 or H8|392|3|2.333|1 9 25 49|
|HIER with delay|220|6|3.361|1 5 13.49 26.63 39.61 46.96 49|

HIER uses [nine northwest gateways](hierarchy.json) on axes 0,3,6 with block widths 3,3,1 and heights 3,3,1. The four interior directions at the central gateway raise its available outdegree to eight. Side and corner gateways have three and two added lanes respectively. Twelve reciprocal gateway pairs span three cardinal steps each. Every directed lane carries one value and one valid bit per clock without shared arbitration or queue contention. A two-clock shortcut needs at least 24 extra value and 24 valid bits, plus fan-in, reset and pipeline-drain logic for an event implementation. The model adds semantic edges, never forwards through an uncharged relay. Mean distances ignore dynamic queues because each lane has a dedicated receiver. Ignoring the extra clock would give 3.082 mean. With pipeline delay the reduction is only 3.98% at 12.24% extra arcs and unchanged diameter. The frozen criterion rules out a pilot. No hierarchy timing, stalls, resource fit or power is qualified.
