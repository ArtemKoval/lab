# Probe note: the EGM drift report over the peak-hours-gate capability

- Date: 2026-12-01
- Source: `reports/2026-11-22-egm-adoption.md`, section 3.4, ordered by
  issue 264 and the change `adopt-egm-drift-probe`.
- Verdict: the probe passes the good-result bar of the report. One real
  divergence, no fabricated findings, and a wall time of 4 minutes 51
  seconds.

## The trust audit

The audit read the 7 skill files and the 10 persona files at tag v0.1.1
of `google/elephant-goldfish-model` before the install. The audit
result is pass:

- The tree at v0.1.1 ships 7 skills, not the 8 the report names. The
  report counts `egm-lite`, and the tag holds no such skill. The audit
  reads what ships.
- Every skill carries `disable-model-invocation: true`, so a skill runs
  only on an explicit `/egm:` command.
- A pattern sweep over all 17 files finds no destructive command, no
  network call, and no credential or token handling.
- The installed copy is byte-identical to the audited tag: the
  marketplace checkout carries plugin version 0.1.1, and
  `skills/egm-drift-report/SKILL.md` matches the audited blob.

## The drift sweep

One headless session ran `/egm:egm-drift-report` over
`openspec/specs/peak-hours-gate` outside the peak window. The sweep
reports one finding. Verification against `tools/peak_hours_gate`
confirms every leg of it:

- The spec requirement at `openspec/specs/peak-hours-gate/spec.md:116`
  says the `status` subcommand reports the current SGT time, the
  in-window state, and the next boundary. Observed.
- `core.py:87` `describe` returns the state line and the boundary
  line, with no time. `cli.py:101` `_status` prints `describe` in text
  mode and puts the time in the `sgt` field of the JSON mode only.
  Observed.
- A live run of `status` prints no time-of-day line, and `status
  --json` carries `sgt`. Observed.

The class is missing feature: the text mode omits a fact the spec
names. The sweep verified the other eight requirements against the
source, the shim, and the wiring, and reports no drift on them.

## Extra verified observation

The `sgt` field of `status --json` carries the SGT wall clock with a
`+00:00` offset suffix. `core.py:30` `sgt` shifts the instant by 8
hours but keeps the UTC tzinfo, so the suffix mislabels the value. The
window math stays correct because every consumer reads the same
shifted clock. This sits outside the sweep's report, and the sweep did
not flag it.

## Notes outside the spec

- The shim comment at `.claude/hooks/peak-hours-gate.sh:7` names a
  change directory that moved to the archive. A stale pointer, not
  spec drift.
- The spec scenario for `status` names only the state and the close
  time, so the suite passes while the requirement text stays unmet. A
  fix needs a spec edit or a CLI edit through one pipeline run.

## Wall time

The `.cc_logging/` records of the sweep session run from
`2026-12-01T03:47:09.450Z` to `2026-12-01T03:52:00.886Z`: 4 minutes
51.4 seconds over 33 hook events. The run writes only its dated report
file. The raw report stays out of the committed tree.

## Prediction outcome

The report records P1 as: the probe over `peak-hours-gate` returns no
drift or only nit-level findings. The refutation rests on the finding
class: the missing-feature divergence sits above the nit level, so the
outcome escapes P1 only under that classification. The outcome
supports P2, which predicts at least one true divergence across the
ten oldest capabilities. P2 itself stays untested here. The
keep-or-port decision of follow-up 3 stays with the operator, and the
evidence here grounds it.

## Limitations

- The note reads one capability folder. One probe run dates one
  agreement and proves the protocol, nothing more.
- The raw sweep file lived briefly in the repository working directory
  before the move out of the tree, because the sweep resolves repo
  paths from its working directory. No commit carries it.
