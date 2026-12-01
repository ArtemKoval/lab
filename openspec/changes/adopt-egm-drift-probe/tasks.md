# Tasks: adopt-egm-drift-probe

## 1. The trust audit

- [ ] 1.1 Fetch the 8 skill files and the 10 persona files at tag
  v0.1.1 upstream into one isolated directory.
- [ ] 1.2 Read every pinned file and record the audit result in the
  probe note.

## 2. The install

- [ ] 2.1 Install the plugin with the two README commands, after task
  1 passes.

## 3. The probe run

- [ ] 3.1 Run the drift sweep over `openspec/specs/peak-hours-gate`
  outside the peak window, in one headless session.
- [ ] 3.2 Record the sweep wall time from the `.cc_logging/` records.

## 4. Verify and note

- [ ] 4.1 Verify each reported finding against `tools/peak_hours_gate`.
- [ ] 4.2 Write the STE probe note at `reports/2026-12-01-egm-drift-probe.md`
  with the date, the audit result, the verdict, and the wall time.
- [ ] 4.3 The raw sweep report stays out of the committed tree.

## 5. Gates and merge

- [ ] 5.1 `openspec validate adopt-egm-drift-probe --type change
  --strict` passes.
- [ ] 5.2 `tools/spec_ste_check` passes on every artifact of this
  change and on the probe note.
- [ ] 5.3 The bridge regen runs after the last spec edit.
- [ ] 5.4 The root suite passes in the worktree. The environmental
  failures the memory notes record, counted at run time, do not count
  against this change.
- [ ] 5.5 The implementation PR merges.
