# Retained investigation notes

1. First ring model bound n was false. The last publication wakes the already true source, consuming n+1 evaluations in a column from a single seed. The input is mode 1 version 1 in each original stream. Acceptance thresholds unchanged.
2. Vivado after synthesis exited 1 on remove_from_collection, unsupported Tcl. Replaced with a filtered input port query. No constraint values changed.
3. Yosys chformal could not lower clocked checks directly. Moved assertions to combinational checks on registered states at explicit step indices. Symbolic input remains unconstrained each step.
4. Icarus with Vivado unisims gave X on pending at 2x2 event 1 after init, expected 1, move 0 expected 1. Reproduced by LIB=unisims with net.sh. Substituting only xeclib passes, as does Vivado XSim with unisims_ver. Simulation library interaction isolated, underlying cause unresolved. Exclude the failing library combination from qualification.
