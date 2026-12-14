# ADR review: port-helix-self-improving

- The ADR review walked `adr/` and the supersession graph. No record
  carries a Supersedes field, so all 23 existing ADRs stay in force.
- The in-force set constrains this design: ADR 0002 (single harness),
  ADR 0004 (STE in specs), ADR 0005 (ub mode and quality tools), ADR
  0010 (spec-governed gates), ADR 0011 (glm-5.3-flash on every role),
  ADR 0016 (fast-mode contract), and ADR 0023 (measurement bar).
- The change introduces one durable decision: vendor whole frameworks
  as-is with pinned provenance. The new record
  `adr/0024-vendor-frameworks-as-is-with-pinned-provenance.md` carries
  it. It extends the vendored-tools precedent of ADR 0005 to whole
  frameworks and supersedes nothing.
- No existing record needs revisiting. The gate-harness, fast-mode, and
  measurement records hold unchanged.
