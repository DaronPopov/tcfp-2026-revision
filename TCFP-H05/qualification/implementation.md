# Implementation review

Each profile contains its own sources in elaboration order and the unchanged
XDC. The signed report paths and checkpoints are pinned in manifest/builds.sha256
under each root. See results/review.txt for extracted endpoints and
../analysis/resources.csv for both implementation stages. User systemd scope
through local Ferrite, matched Vivado 2025.2 flow, SIDE=2. No seed search.

Both target xc7a35tcpg236-1. W5 100 MHz through PLL and BUFG to 50 MHz.
All active pins LVCMOS33. Button U18 and RX B18 have no synchronous input
delay. Only their first synchronizer D pins are excepted. CDC reports
two safe endpoints. Review also depends on lock synchronization, stable
clock and settle delay in h01.v. No assurance before clock and pad control.
TX A18 and LD0 U16 retain the 15 ns maximum. No missing clocks or
unconstrained internal endpoints. No critical DRC or timing waiver.
Ordinary DSP input and output pipeline advisories, asynchronous register
packing limits, memory timing and wide multiplier warnings remain.
These concern resource inference and timing optimization. No change to
arithmetic or reset policy to remove them.

R minimum hold from s5_next_state[72] to curr_state[72] is 10 ps, same
narrow margin as R2. C minimum is tile_state[120] to curr_state[120]
at 24 ps. Setup minima include TX to output in both designs. Both meet
the modeled criteria with zero total negative setup and hold slack.
Relative to R, C uses 15 fewer LUTs, one fewer FF, 285 more occupied
slices and 19 fewer routed nets, with unchanged DSP and RAM. Placement
spread increased. Setup margin dropped 83 ps and hold improved 14 ps.
No timing-corner simulation, empirical voltage sweep, physical pad
measurement or independently calibrated clock. Original device revision
and 49-tile limitations continue.
