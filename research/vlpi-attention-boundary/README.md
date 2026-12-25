# EIS-VLPI-ATTENTION-BOUNDARY-MATRIX-001 v0.1.0

Separate Python artifact for matched conventional-attention and Tian-style KKA boundary accounting.

- Both graphs retain electrical-input E/O and final O/E when the consumer is electronic.
- Conventional graph counts electronic SoftMax and intermediate detection/remodulation.
- KKA graph has no conventional electronic SoftMax node; residual remodulation is an explicit input.
- Unknown energy values remain null. Totals and savings are withheld until all required energy terms are supplied.
- Zero intermediate KKA O/E and SoftMax entries mean graph-absent operations, not zero KKA circuit power.
- Checked-in fixture is synthetic, with intentionally unknown energy inputs; it is not Tian measurement data.

Run tests and sidecar:

    python -m unittest -v
    python eis_attention_boundary.py --input-json synthetic-input.json --output attention-boundary-sidecar.json

The companion sweep_bridge.py executes this matrix alongside the existing v0.3.1 feasible-volume sweep. It deliberately does not inject unpinned boundary costs into the legacy KKA/OE ratios. The combined sidecar makes the two models auditable together while preserving the legacy model's limitations.

Evidence class: SCENARIO_ACCOUNTING_NOT_MEASUREMENT. No PDK extraction, measured modulator/detector energy, optical loss, thermal/control characterization, accuracy-equivalence test, or workload operation mapping is implied.
