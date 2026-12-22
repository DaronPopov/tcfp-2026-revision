# What happened at reset

Initial H05-C powered1 ended with sequence 12 at epoch 1. The 180-second
warm1 wait ended before confirmation with no traffic. The first new open
(postreset) was a separate observation after the button action. It saw
quiet input, then 521D → 04010000, 76 → D22E2737, 65 → 00000003.
Expected epoch 2. The host rejected the session, closed the handle and
issued neither calibration nor computation. The owner then confirmed two
separate button presses. This rejected first attempt is preserved.

H01 wrapper h01.v synchronizes the button and holds reset through
settle[18]. h02_timer.v clears armed during reset and sets it only when
usable. A reset after rearming increments epoch once unless exhausted.
Two presses separated by readiness predict epoch 3. Two assertions during
a single unarmed period need not advance it twice. The exact-source bench
in C/simulation/two.sv reproduced 1, 2, 3 with armed high at each check.
See C/results/two.log. This supports the owner account. The physical
interval, intermediate epoch and signal transitions were not captured.

Before the separate tworeset open we pinned both prior records and the
exact three diagnostic responses. The client expected 1 + 2, checked
both calibration snapshots at sequence zero, initial register values
and cleared state, then verified a 137-clock prefix at sequence one.
No condition was weakened. This diagnostic cannot stand in for the
planned continuously observed one-reset trial.

The owner confirmed subsequent power removal. USB enumeration showed
an approximately 3.31 s gap before the serial endpoint returned.
The cold observation starts after enumeration. Configuration bytes
were recorded only during each loader invocation. H05-C had 31613,
31612 and 31612 bytes in order, each starting with 89 zeros but with
different hashes. The passive control and loader data in the parent
report remain relevant. No source attribution to a particular pin,
bridge, host driver or historical H04 prefix is justified.
