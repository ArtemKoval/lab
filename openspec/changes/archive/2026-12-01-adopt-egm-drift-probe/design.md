# Design: adopt-egm-drift-probe

## Cited lessons

- `spec-ste-gate-scope`: the STE gate scans every `.md` under
  `openspec/changes/`. Every artifact passes `tools/spec_ste_check`
  before the push, and the probe note passes it too.
- `gh-publish-account`: the worktree guard refuses credential-injected
  git pushes. The push goes through the Git Data API script over the
  ArtemKoval token.
- `mechanical-edit-verification`: one authority per subject. The gate
  and the suite arbitrate, and each reported finding verifies against
  the named files in the tree before the note accepts it.
- `worktree-shared-venv`: fresh worktrees lack venvs. The suite runs
  use the main checkout interpreter by absolute path.

## Decisions

1. **One headless session runs the sweep.** The issue orders one probe
   session. The run goes through `claude -p` in the repository root,
   not through this loop session. One context, no subagents, and the
   session-start hooks record its events to `.cc_logging/` for the
   wall time.
2. **The trust audit precedes the install.** The report follow-up 1
   orders the audit first. The 18 upstream files at tag v0.1.1 arrive
   in one isolated directory, and the probe note records the audit
   result. The install runs only after the audit reads every file.
3. **The raw EGM report stays out of the tree.** The sweep writes its
   dated report file outside the repository. Only the STE probe note
   lands under `reports/`.
4. **The tag pin is v0.1.1.** The report read the release at v0.1.1,
   and the audit reads the same tag, so the audit matches the install.
5. **The drift sweep stays one command.** The review commands of the
   plugin stay out of this run. The report rejects them for the house
   flow, and this change adopts the drift skill only.

## Surface map

| Probe step | Surface | Verdict |
| --- | --- | --- |
| Trust audit | 18 files at `v0.1.1` upstream | before install |
| Install | user-level plugin, two README commands | no repo file |
| Sweep | `openspec/specs/peak-hours-gate` | one command |
| Verify | `tools/peak_hours_gate` | per finding |
| Note | `reports/<date>-egm-drift-probe.md` | STE, wall time |
