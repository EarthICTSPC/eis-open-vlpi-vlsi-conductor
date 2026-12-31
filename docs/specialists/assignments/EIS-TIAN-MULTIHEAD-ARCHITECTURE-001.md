# EIS-TIAN-MULTIHEAD-ARCHITECTURE-001
## Research assignment: mapping LLM attention heads to KKA resources

**Status:** DRAFT / NOT DISPATCHED. Architecture research only.

### Question
How should logical transformer attention heads map onto KKA cells, tiles and interconnect, and when is head-oriented parallelism useful?

### Source-grounded starting point
The Tian 2025 paper's small ViT experiment divides attention work into two heads, each represented as a 10×5 computation, computes the heads separately and combines their results. This is not a general LLM head-to-chip mapping rule. A model head is a logical tensor partition, not inherently a physical die, tile or optical core.

### Candidate mappings
- Several heads time-multiplexed on one KKA tile.
- One head distributed across multiple KKA cells or tiles.
- Multiple heads spatially parallel in one package.
- Head-oriented hierarchical groups with shared distribution and aggregation.
- Hybrid mappings that differ between prefill and decode.

### Work packages
1. Specify tensor dimensions, head dimension, sequence length, batch, Q/K/V projections and output aggregation.
2. Define operand encoding and scheduling; preserve the distinction between KKA_PHYSICAL_PRIMITIVE and KKA_ATTENTION_OPERATOR.
3. Quantify cross-head isolation, synchronization, routing, fan-out/fan-in and aggregation.
4. Compare prefill with decode, including KV-cache movement and small-batch utilization.
5. Include non-attention work and electronic interfaces; do not assume photonic acceleration of embeddings, MLP, normalization, sampling or KV-cache.
6. Explore head counts and dimensions as model parameters, not fixed hardware constants.

### Required outputs
- Mapping specification and tensor-axis conventions.
- At least three candidate mapping diagrams and resource tables.
- Scheduling/utilization model for prefill and decode.
- Failure modes: head interference, underfill, routing congestion, calibration drift and electronic bottlenecks.
- Test vectors with exact numerical reference semantics.

### Acceptance criteria
- Each mapping preserves model-level attention semantics within a stated tolerance.
- Physical resources are counted explicitly; logical heads are not equated to tile count without proof.
- Report throughput, latency, energy, area and utilization with assumptions.
- No claim beyond demonstrated or independently reproduced evidence.
