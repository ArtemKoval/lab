# ADR Review Manifest

- Status: completed
- Review date: 2026-12-03

## Review Summary

ADR review completed for this change. The port introduces one new
architectural decision of its own: the home of the fulfillment funnel.
Every other engine surface the pack uses stands as it is, so the in-force
records review clean.

## In-Force ADRs Reviewed

- 0001 - add intent driven harness
- 0002 - claude code single harness
- 0003 - adopt superpowers execution mechanics
- 0004 - enforce STE in specs
- 0005 - adopt ub mode and quality tools
- 0006 - adopt handover telemetry
- 0007 - crm engine with domain packs
- 0008 - local emulator first AWS targets
- 0009 - ops automation core
- 0010 - adopt spec governed agent gates
- 0011 - pin glm 5.3 flash on every role
- 0013 - grant the loop the automation authority with a run lock
  (supersedes 0012)
- 0014 - scheduled saturation pass
- 0015 - remove the fde mutation carve out
- 0016 - fast mode delivery contract
- 0017 - self-hosted Langfuse tracing
- 0018 - library assignment history discipline
- 0019 - pack vocabulary and award units
- 0020 - garage desk policy carries the routing rules
- 0021 - harness lessons carry attempt ledgers

0012 is superseded by 0013 and stays historical. No in-force record
contradicts the port. ADR 0007 fixes the pack seam the supplychain pack
joins. ADR 0019 owns the vocabulary feature that carries the pack's desk
words. ADR 0020 sets the pattern this port follows for policy in pack
documents. ADR 0011 pins the dspy-gate roles and does not reach this
ungoverned change or the vision lane, which names its own model pin with
an override.

## New Durable ADRs Created

- 0022 - supplychain desk policy carries the fulfillment funnel. The five
  funnel stages live in the pack policy documents and the case types,
  never in engine code, because the engine contract passes contract,
  plans, request, and approval limit only. The board, the charts, and the
  ERP features of the source stay outside the pack contract, and each
  needs a superseding record under ADR 0007's vocabulary clause.
