# First reference transaction

This is the first executable software/reference milestone for
`EIS-KKA-CODESIGN-EVALUATOR-001` v0.2. It consumes the frozen logical
two-input interference convention as a dependency. It does not modify the
frozen Tian PIC interface contract and does not claim a physical PIC topology.

## Run

From this directory:

```sh
python -m unittest -v
```

The tests use only the Python standard library.

## Scope

- Input operands are complex values represented by real/imaginary components.
- The parameter state is versioned and must be committed, settled, calibrated
  when required, and valid at the computation timestamp.
- The logical reference uses
  `S = (A + B) / sqrt(2)`, `M = (A - B) / sqrt(2)`,
  and reports `P_S`, `P_M`, and `P_S - P_M`.
- The known-answer fixture uses `A=1`, `B=i`, giving `P_S=1`,
  `P_M=1`, and differential output `0`.

The fixture's parameter payload and calibration evidence are explicitly
synthetic references. The test proves only that this software reference
enforces its declared abstract state rules and computes the declared equation.
It does not validate physical settling, calibration accuracy, laser/system
energy, latency, or a fabricated PIC.
