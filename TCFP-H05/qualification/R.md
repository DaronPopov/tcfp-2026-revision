# H05-R closure

Root manifest/image.sha256 is the actual loaded file. Rerouted with preserved
R2 RTL. analysis/payload.py verifies the configuration payload. First
powered boot passed 12 fixtures, followed by owner reset epoch 2, owner
cold start epoch 1 and second powered boot epoch 1. First reconnect on
this latter image stopped after reading mode. The incorrect constant
expectation was in the client. See startup/CONTRACT.md and results/mode.log.
No failed read was accepted. The corrected client verifies all 32 bits.
Two authorized new reconnects and a separate replay followed, without
changing the hardware. This is a versioned correction within the campaign.

See analysis/startups.csv, passive.csv and results/accepted.txt. Three
loads each received 41280 bytes strictly inside the load command. All
other observed passive windows were quiet. Six accepted startup checks
and a separate replay, one prior reconnect failure. Overall 1649 validated
programs, 63703 retirements. Replay alone 1632 executions, 63646 retirements,
1020 distinct fixture IDs including all first 1000, 1017 distinct ordinary
packet transcripts. Exact agreement with paired H02 outputs and cycle
predictions. Host median for the ordinary exchange 95.971 ms, additional
telemetry median 16.010 ms. Distributions include repeated inputs. The
owner accepted bounded use as the controller foundation, not closure
of causal evidence. H04 cold failure and H05 initial runner failure stand.

For the division subset, filter analysis/paired.csv for replay and family
alu, joining commands.csv on session and sample with index 0 and opcode 4.
Use nearest-rank p95. This excludes batch and other arithmetic classes.
