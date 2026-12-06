# The Freehand whitepaper against this harness

An analysis of "Freehand: The Bitter Lesson Comes to Agent Harnesses"
(Zeng et al., December 2026, arXiv 2612.02442) and of what applies to the
agentic harness of this repository. The paper: <https://arxiv.org/pdf/2612.02442>.
Date: 2026-12-06. Method: one analysis workflow over 56 agents. Four readers
mapped the paper's 31 pages, one reader inventoried this harness's 25
surfaces, 33 mechanism proposals carried a proposal step and a two-skeptic
refutation round, and one synthesizer ranked the survivors. Five proposals
did not survive refutation. The synthesizer converged the 28 survivors into
13 ranked items by mechanism family. One reader verified every number below
against the paper's text.

## The paper in brief

Freehand strips an agent harness to one loop, one bash tool, a prompt of
about 200 words, and a per-turn status footer. The model sets every
command's timeout, edits its own transcript file, and reads its own cost
meter. The host keeps only boundaries: permissions, sandboxing, and total
budgets.

The evidence is tier-conditional. On frontier models (GPT-6-astra, Claude
Opus 5.5, Gemini 4 Carbon) Freehand outscores each model's first-party
harness in all 11 settings. The margin is 5.1 points on average at 49
percent lower cost, with the fastest average runtime. On lower-tier models
from the same families the order reverses. The first-party harnesses win
by 5.1 to 6.7 points there (Figure 5). The controlled ablation attributes
the gains. The restoration of a heavyweight prompt and tool suite inside
the minimal loop lowers accuracy and raises cost. The removal of context
self-management raises cost at unchanged accuracy. Claude Code's runtime
reminders alone inject 38 to 199 blocks per task. That reminder load
roughly doubles the model turns at matched command counts.

The paper's one-line design rule is a quotation: "give the model a shell,
its own memory, and a meter, and let it decide everything else." Its
one-line caveat: the same presets that cage a frontier model are the
crutch that helps a weaker one.

## What this harness is

This repository runs a contract-heavy Claude Code harness on one served
tier: glm-5.3-flash through z.ai (observed). The inventory counted 25
surfaces, with one surface per named skill, hook script, spec layer, tool
system, or wiring file. The surfaces include a charter injected at every
session start, ten hook scripts wired across six hook events, the
feature-pipeline skill with steps 0 through 14, OpenSpec behavior specs
with a mechanical STE gate and a human gate in the issue loop, the
dspy-gate eval system with one governed module, the crm pack seam, the
memory kit, the telemetry and residue tools, and the quality gates. The
charter and the pipeline inject heavy model-facing instruction by design.
The paper's audit would classify this stack as a first-party preset
harness in the A1 and A2 sense.

## Findings

- (observed) The paper's central result is a crossover, not a verdict.
  Minimal harnesses win above the crossover and lose below it. This
  harness serves a mid-tier model (inferred placement, because the paper
  tests no GLM model), so the paper's frontier evidence does not transfer
  to it directly, and the paper's lower-tier evidence actively supports
  the preset-heavy stance here.
- (observed) The measurement protocol transfers at any tier. The paper
  reports score, per-task cost, and runtime with per-round spread, and
  each ablation changes one component at a time.
- (observed) The host-boundary rule is tier-independent. The paper keeps
  permissions, sandboxing, and total budgets with the harness on every
  tier. This repo's peak-hours gate and the dspy-gate eval budgets in
  gates.yaml already follow part of that rule. No ceiling covers general
  agent sessions.
- (observed) Reminder overhead is a measured cost, not a stylistic
  complaint. The audit counts reminder injections that roughly double
  model turns on the audited harnesses.
- (derived) The unattended model-backed loops of this harness (the
  process-issues loop and the plugin ralph-loop) spend real money with no
  stop. The paper puts total budgets with the host, and this repo
  holds no spend ceiling for agent sessions.
- (derived) No measurement in this repo separates harness effects from
  model effects. The dspy-gate eval runs on one governed module, and the
  delivery gates measure code, not the harness.
- (inferred) The crossover for GLM models sits somewhere between the
  paper's tiers. The paper tests no GLM model, so the local answer needs
  a local experiment.

## The ranked plan

1. **Adopt now: ADR 0023, the tier-conditional preset stance.** One
   record binds the heavy-stack decision to the flash pin. It names the
   crossover probe, so a future frontier pin cannot silently inherit a
   stance that the paper reverses. Next probe: word the DeepSeek V4.1
   Flash result as the cross-family analog, with its 5.1-point lead for
   the first-party harness at the lower tier.
2. **Adopt now: the measurement bar.** Every harness or prompt change
   reports score, cost, and runtime with per-round spread, and changes one
   component at a time. The handover telemetry already collects the data,
   so this costs a convention, not a build. Next probe: measure the
   cross-round spread of the dspy-gate ticket-triage eval to set the
   repo's noise floor.
3. **Park with a probe: the crossover experiment.** One minimal-prompt arm
   against the standard harness on the governed module, three rounds each.
   This one number decides items 6 and 7's urgency. Next probe: price
   the two arms from the existing eval harness before running them.
4. **Adapt with conditions: an unattended-loop budget gate.** The paper's
   host-budgets rule is tier-independent, and the repo holds no spend
   stop. The refutation fix applies: read the spend from session
   transcripts through the handover-telemetry pricing, not from the
   logging log. Default off until the past sessions set the distribution.
   Next probe: price the past process-issues runs and set the cap.
5. **Adapt with conditions: sandboxed Bash by default.** The paper pairs
   sandboxing with the host side, and agent commands here run on the macOS
   host directly. Roll out in stages: a deny-log pass over one gate cycle
   first, because the allow list must carry gh, the apfel socket, and the
   statusline interpreter. Next probe: the deny-log pass names the gaps.
6. **Park with a probe: a model-facing resource footer.** The paper never
   ablates the footer alone, and its value rides on delegation this tier
   may not carry. Next probe: hand-test a pasted footer line in a few
   real sessions before any hook exists.
7. **Park with a probe: wait-and-batch guidance.** The paper's polling
   waste evidence is frontier-tier case study material, and no repo
   surface names the discipline yet. Next probe: count foreground
   timeout-retry pairs in the session transcripts.
8. **Park with a probe: a repeat-call loop detector.** DeepSeek Harness
   injects advisory reminders after 3, 5, and 8 consecutive identical
   calls, and the paper never ablates the rule. Gate any hook on one
   observed incident here. Next probe: scan the transcripts for three
   consecutive identical tool calls.
9. **Reject: wholesale minimalization.** The 200-word prompt, the single
   bash tool, and the self-edited transcript fail this repo's tier test,
   and the anchored write gates make the structured tool surface
   load-bearing here.
10. **Reject: model-side context self-management.** The ablation shows
    the mechanism is accuracy-neutral, and its measured cost benefit waits
    on the crossover probe. This repo runs short units, adoption needs a
    second harness that supersedes ADR 0002, and the mechanism breaks the
    append-only audit record.
11. **Reject: GUI automation and code-as-action tool loops.** No GUI
    surface exists here, and the crm and dspy-gate contracts assert on
    named tool calls. The vision path already runs as deterministic
    capture with a rubric grade.
12. **Reject: prompt slimming against false refusals.** No repo surface
    carries refusal-inducing copy, and the fix for an observed halt is one
    charter line, not a weight cut.
13. **Reject: automated harness evolution and runtime model-decided
    budgets.** The paper's cited evolution evidence shows cross-task
    degradation, the protected gate paths block the write path, and the
    operator owns the eval budgets in gates.yaml already.

## Tensions

- The headline says strip the harness. The tier finding says the opposite
  for a mid-tier model. The plan holds both halves and makes the crossover
  probe the referee.
- The single-bash primitive strips the tool suite. This repo's anchored
  write gates make that suite load-bearing, so the same move is a gate
  bypass here.
- The charter injects heavy instruction at every start. Axis A1 calls that
  a cage on frontier models and the tier evidence calls it the crutch that
  works below the crossover.
- The meter pays off only when the model owns a lever. This harness gives
  the model no lever on routing, compaction, or pacing, so a footer alone
  buys awareness without action.
- Every added rule adds prompt weight on a credit-metered tier, and the
  paper measures reminder overhead as a near-doubled turn count.

## Limitations

- The paper tests no GLM model. The crossover placement for this repo's
  tier is inferred, not measured.
- The workflow's refutation round ran two skeptic lenses per proposal.
  A third lens (operator-habit cost) sat outside the round and lives in
  the tensions instead.
- The report ranks directions and carries no implementation. Each adopt
  item needs its own pipeline run.

## Open unknowns

- The local crossover: status open. Next probe: the minimal-prompt arm on
  ticket-triage, three rounds, priced first.
- Unattended-loop spend: status open. Next probe: price the past
  process-issues transcripts.
- Polling and timeout waste at this tier: status open. Next probe: count
  timeout-retry pairs in the transcripts.
- Repetition loops at this tier: status open. Next probe: scan for
  consecutive identical tool calls.
- Sandbox gaps: status open. Next probe: one deny-log pass over gh, the
  apfel socket, and a gate suite.
