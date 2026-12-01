# Proposal: adopt-egm-drift-probe

## Why

The EGM adoption report at `reports/2026-11-22-egm-adoption.md` recommends
the hybrid option: install the plugin at user level for the drift-report
skill only, and decide keep or port from probe evidence. Issue 264 orders
the first probe: the operator tagged `human-approved`. The report records
the probe protocol in its section 3.4 and the trust audit as follow-up 1.
Confidence: observed (the report), observed (the approval).

## What Changes

- The `egm-drift-probe` capability pins the probe protocol: the trust
  audit before any install, one drift sweep over one capability folder
  with live code outside the peak window, verification of every finding
  against the named files before acceptance, the STE probe note under
  `reports/` with the wall time from `.cc_logging/`, and the raw EGM
  report out of the committed tree.
- The first run targets `openspec/specs/peak-hours-gate` against
  `tools/peak_hours_gate`, per the report section 3.4.
- A "No drift detected" result is a valid result: it dates the agreement
  between the spec and the code.
- The plugin installs at user level with the two README commands. The
  install changes no repository file.

## Capabilities

### New Capabilities

- `egm-drift-probe`, with the requirements above.

### Modified Capabilities

None.

## Impact

- `reports/` gains one dated STE probe note with the audit result, the
  verified findings or the no-drift verdict, and the wall time.
- No harness code changes. The plugin sits at user level, outside this
  repository's version control.
- The keep-or-port decision of the report follow-up 3 lands in a later
  change, grounded on the probe note.
- The diff touches no protected gate path, so the pull requests need no
  `gate-integrity: acknowledged` line.
