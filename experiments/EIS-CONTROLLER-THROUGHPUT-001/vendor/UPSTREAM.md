# PicoRV32 upstream provenance

- Repository: https://github.com/YosysHQ/picorv32
- Pinned commit: `ef203c2b0a3fb793280f5114941416c425c5b461`
- Source file: `picorv32.v`
- License: ISC; see `COPYING`.
- The upstream RTL is vendored unmodified. EIS benchmark integration and testbench code are separate files.

Upstream README documents the native valid/ready memory interface and optional trace interface. This experiment enables `ENABLE_TRACE` to count retired instructions in simulation. It does not modify the CPU core.
