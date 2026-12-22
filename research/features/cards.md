# A05 predeclared application and trials

## Select F4 and F2 together

**F4 channel activity meter.** For T aligned samples of D channels, X[c,t] is an int16 ADC count interpreted in units of 1/256, no missing values. Return each channel's energy min(M,Σ X²) in raw Q16.16 units with M=2147483647. Targets multichannel activity monitoring with an explicit overload plateau. One output per channel is sufficient for this statistic, not for reconstructing signals. Map time to rows and channels to columns. Convert to raw lane by ×256. Square into bias, copy to phase, scan by unit north with the terminal mask. Read the last row with Q. Each block returns a 16-byte tuple per real column. Sum nonnegative blocks with a cap. Reject any biased rounding, unsafe clipping, alias or padding error.

**F2 channel-pair screen.** On the same input, output a D×D byte matrix, upper triangle one exactly when |Σ X[i,t] X[j,t]| ≥ K with K=T×512². Other entries zero. This is a raw cross-product screen, without centering or normalization. Together with F4 this is the complete job. Bound each energy by accumulating exact unsaturated block results and using valid_rows×2³⁰ for any saturated block. Sort channel IDs by descending bound then ID. Issue only unordered pairs with bound product ≥ K². Compute exact signed dot products on original immutable data, merge by unique index. Use 128-bit bound products. Reject any false negative, duplicate, mismatched channel ID, ordering error or unsafe use of a saturated score. This is Class II host scheduling, with Class I fixed blocking. No learned model. No claims of device-derived independence.

## Alternatives screened before implementation

|Candidate|Decision and criterion|
|---|---|
|F1 local detail|A04 detail yields a whole field. Signed residual sums can cancel. A two-hop halo consumes four cells per axis of a padded grid. Reject the zero-sum discard rule.|
|F3 dynamic regions|A01 cuts are supplied. No demonstrated opcode converts an arbitrary boundary predicate into safe descriptors. Use a fixed partition and host screen.|
|F5 feature mixing|The energy mapping is a diagonal quadratic transform. An arbitrary learned dense projection needs independent coefficients and cross-channel routing absent from this lowering. No PCA claim.|
|F6 incremental|The new square deposit destroys raw input on device. Replacing an input after clipping invalidates a delta rule. Recompute complete windows, including a repeat and edits in model controls. No incremental speedup claim.|

## Design lock

Synthetic integer signals, Python Random seed 50500+D×100+T for each shape. Development fixture 8 channels × 8 samples including clipping, near-zero, cancellation and threshold equality. Replay all its blocks through both frozen controllers. Held out 15×13, 65×29 and 257×29 (D×T), each with sparse, mixed and dense inputs. Clustered common signed waveform with bounded jitter on every eighth or every second channel, faint background with gaps elsewhere. Dense independent uniform signed counts. Entire job returned once after all blocks. All layouts channel-major with time contiguous. Structural hypotheses fixed before timings. Include ternary exhaustive small and hostile saturated pairs. No tuning on held results.

B0 optimized direct CPU, avoiding zero channels. B1 CPU exact energies plus sorted range scheduler. B2 same scheduler with chip interval bounds, legal input serialization and reply validation. Compare one and four CPU threads, native C++20 -O3 -march=native, 11 batch means after two warmups. Simulator checks all retirement states separately. Use identical output contract. No GPU required. Count first upload once per window, one launch per block, no overlap. Show zero-wire, nominal and extra waits. Timing and reduced dot counts are separate conclusions.
