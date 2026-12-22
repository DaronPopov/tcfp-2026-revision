# Predeclared H04-R protocol

After exact approval only. Target 20 powered loads including powered1
(signature, V ready, M calibration twice, initial registers and grid, first
prefix then 11 other cases). One owner reset, one owner power removal with
fresh volatile load and 20 ordinary runner restarts. Each remaining startup
gets the same startup checks and fixture zero, except reconnect verifies the
complete previous M twice and last grid in place of a new epoch. Alternate
zero and 100 ms added delay for the powered and reconnect series. One extra
runner restart for replay, separately counted, with 32 + 1000 + 30 x 20
fixtures in original order. No compute until startup passes. One unexpected
response, stale byte, timeout, status, grid, calibration, interval or epoch
failure stops the series. No retry. Earlier complete trials remain recorded.
Manual scope is reduced from 10 cold and 50 warm. Host observation starts
after programming return and includes STAT, serial open and USB transport.
No inference of internal readiness time from this bound.
