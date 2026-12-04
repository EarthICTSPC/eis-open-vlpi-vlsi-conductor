# EIS-FCL-FPL-001 independent Python reference

This package implements the frozen abstract two-complex-field identity. It is
independent of the Physlib Lean source and uses only the Python standard
library.

## Run

From the repository root:

```bash
python -m unittest discover -s tests/eis_fcl_fpl_001 -v
python verification/eis_fcl_fpl_001/run_reference.py
```

The runner writes
`evidence/EIS-FCL-FPL-001/python-reference-run.json`. GitHub Actions uploads
that file as a workflow artifact; the generated evidence is not committed by
the workflow.

## Numerical method

The direct route forms the combined field and computes its squared magnitude.
The decomposed route independently evaluates the two squared magnitudes and
the real conjugate cross-term. Both use Dekker two-product residuals and
`math.fsum` to reduce avoidable binary64 rounding loss. This does not alter
the contract's (10^{-12}) absolute and relative acceptance tolerances.

The first hosted run using ordinary rounded products found two failures among
10,000 fixed randomized samples. Both were near-cancellation cases. Those
inputs are retained as named regression vectors. The implementation was then
changed to compensated product/summation; the corrected run must pass the
same frozen tolerance before computational acceptance can be considered.

## Reproducibility

- PRNG: specified SplitMix64 implementation in `run_reference.py`
- Seed: `0xE15FC1F1001`
- Randomized samples: 10,000 complex input pairs
- Runtime: Python 3.14.4, pinned in the workflow
- Dependencies: Python standard library only

The evidence record includes every input pair, both outputs, absolute and
relative errors, per-case acceptance, source hashes, runtime, PRNG details,
and the evidence-class boundary.

## Evidence boundary

A successful Python run is computational evidence for the recorded finite
test set only. The universal algebraic identity remains supported by the
separate Lean evidence. No simulation, measurement, detector qualification,
MZI qualification, or foundry qualification is performed here.
