# Cold-start rejection · H02 experiment 1

The first test32 process exited 1 at sample zero, before any Y. Signature, capabilities, status, count and zero readback matched. M returned version 48303201, epoch zero, sequence zero, flags 8, zero data and 1/2/10/100/1000/10000. The runner rejected epoch zero. See manifests/rejected.sha256 and results/trial.log.

The signed checkpoint contains 32 FDREs initialized to zero with a common enable and a separate resetting FDRE initialized to zero (results/inspect.log). The design relies on the first sampled assertion edge, even before the PLL has settled. Suppressing the first epoch write alone in verification/digital/recovery.sv reproduces all 96 reply bytes and predicts epoch one after deliberate reset (results/injection.log). This is a sufficient simulated fault, not an identified physical cause. No acceptance of epoch zero or transfer of results to unattended cold boot. Retain the first failure when analyzing any later sessions.

For this bitstream use a separately approved center-button reset while the clock is stable and verify zero state, fresh epoch, calibration and sequence before measurement. No automatic retry. Future revision should register epoch on qualified reset release after lock and test multiple cold starts.
