# Two commands per round

Run from the repository root with Python 3. Run without optimization so the checks are active.

~~~bash
python3 -B algorithms/spatial/example.py
python3 -B algorithms/spatial/records.py
~~~

The example prints segmented sums of ones and two versions of a single-source wavefront. The first cone gives path multiplicity. The second prints Boolean reachability as 0/1 after decoding 0 and INT_MAX. The example checks each answer against an independent topological pass for two different initial phase planes.

- [Registry v1](registry.csv) names the mappings. The [cards](cards.md) give selection and rejection criteria. The [report](../../research/spatial/README.md) defines rank and exact clipping.
- [Search](search.py) screens tiny scalar cases. [Program](model.py) represents a square grid, shared weights, word body and repeat count. Its packets method produces bytes in memory. [Reference](portfolio.py) implements the independent topological evaluation. [Dependencies](depend.py) generates support sets and two-run bit-vector queries.
- [Checker](check.py) compiles the two source lists from the profile JSONs and drives the [simulated controllers](bench.sv). The frozen C++ oracle is a separate executable. No live runner, device node or vendor tool is needed.
- [Verification](verify.sh) regenerates holdout results, search, dependency records and both digital traces in temporary space and compares them to the sealed records. Use the [formal build](../../formal/spatial/build.sh) for the proof audit.

The input format for the stored records is row-major grid tuples (p,F,C,b), raw signed weights N,S,E,W, body as unsigned decimal words, and a repeat count. The checked template fixes tag zero, full linear mode and one global step. The CLI accepts no remote jobs.
