# Independent Review Brief — EIS-KKA-CODESIGN-EVALUATOR-001 v0.1.0

Please review the exact contract at this branch and commit:

- Branch: `eis-kka-codesign-evaluator-001`
- Contract: `docs/02-architecture/EIS-KKA-CODESIGN-EVALUATOR-001/contract.md`
- Draft commit: `b4f5911b5e53de986911ce9c38b0ce78192b0ec5`

This is a review draft, not a frozen specification. Do not silently rewrite assumptions or fill missing physical parameters.

## Review questions

1. **Research framing:** Is the objective—useful inference energy reduction and an ICT CO2e down-trajectory—measurable and correctly bounded? What baseline and accounting choices are missing?
2. **Tian/KKA fidelity:** Does the contract distinguish what Tian et al. report from what EIS proposes or has yet to recover? Are any claims about KKA semantics, tiling, weights, or scale too strong?
3. **Dynamic state:** Are dynamic input operands, static parameters, reloadable weights, runtime-dynamic weights, and dynamic optical programming correctly distinguished? What hardware constraints must be added?
4. **Electronic–photonic interface:** Is the proposed transaction boundary sufficient to test? Which signal, timing, calibration, control, readout, or failure semantics are missing?
5. **CHEETAH transfer:** Which optimization abstractions may transfer, and which need a new photonic/electronic physical model? Are certificate claims scoped correctly?
6. **Lean 4:** Are the proposed formalization milestones tractable and mathematically meaningful? Which theorem should be the first nontrivial Lean milestone?
7. **Aristotle/Harmonic:** Is the optional role accurately bounded? What can be formally verified at the RTL/software boundary, and what remains outside it?
8. **LLM strategy:** Is a model-agnostic source-grounded agent the right first step? What evidence would justify prompt specialization or fine-tuning?
9. **CI:** Are C0–C7 gates ordered correctly? Which checks should be deterministic and cheap, and which require explicit simulation budget?
10. **Missing risks:** Identify contradictions with existing EIS contracts, hidden assumptions, missing acceptance criteria, or architecture risks.

## Required review format

For every finding, provide:
- severity: BLOCKER / MAJOR / MINOR / QUESTION;
- exact section and quoted phrase or field;
- issue and technical rationale;
- proposed correction;
- evidence or source needed;
- whether the issue blocks the first interface-transaction milestone.

End with:
- overall verdict: ACCEPT / ACCEPT WITH CHANGES / REVISE;
- top five changes before v0.2;
- one proposed first Lean theorem;
- one proposed first interface transaction test.

Do not claim physical validation, arbitrary KKA tileability, dynamic-weight capability, or global optimization unless the evidence specifically supports it.
