# Stop and recovery

Stop issuing packets on the first unexpected status, stale byte, timeout, busy anomaly or mismatch. Do not retry programming to test whether it worked. Preserve the partial JSONL and command log. Inspect the actual JTAG status and heartbeat before considering serial diagnostics. Stop immediately if the board behaves abnormally or gets unexpectedly hot. Ask the owner to safely disconnect power and inspect before proceeding.

A center-button reset clears runtime state on this design. It does not restore the previous volatile image. Volatile configuration displaces that image, whose previous bytes are not backed up. Normal owner-controlled power cycling uses the board's existing boot selection. No automatic power cycle, flash command, jumper change or restoration of a guessed image is part of H01.

For a mismatch, preserve the packet index and both byte strings, extract the matching case from algorithms/2.json, reproduce against the original event file and stage any repair in a new candidate. The serial port must be confirmed again after reconnection. A new bitstream or new physical load requires explicit owner approval. To return to the research baseline, open /home/daron/TCFP. No worktree or project settings were redirected.
