# 0024 - Vendor whole frameworks as-is with pinned provenance

- Status: accepted
- Date: 2026-12-14

## Context

ADR 0005 vendored small gate tools with pinned commits and owned code.
The Helix framework port needs the same move at a larger scale: more
than one hundred modules, upstream dependencies, and an upstream test
suite. The lab authors none of that code, and the quality gates cannot
hold it in this change.

## Decision

The lab vendors whole frameworks as-is under `tools/<framework>/`. The
copy pins one upstream commit, stays byte-identical to it, and carries
a provenance file that names the commit, the license, the requirements
trim method, and the cut list. An import scan derives the trim. The
quality gates hold the owned files only, and the upstream suite gates
the copies behind one opt-in gate variable. Durable records are
version-controlled JSON, and mutable binary stores stay untracked.
Rejected options: a stdlib rewrite, because the operator chose fidelity
and breadth. Gates over the vendored modules now, because more than
one hundred unauthored modules cannot clear the mutation bar in one
change. Committed binary archives, because binary churn in version
control fights the diff review.

## Consequences

A clean clone carries the whole framework source and builds one heavy
venv on demand. Vendor updates ride a new port change with a new pin,
so drift stays visible. The saturation ratchet can extend over the
owned CLI later. The upstream suite is the only conformance evidence
for the copies, so a broken upstream pin surfaces through the opt-in
lane or the first real round, not through the default suite.
