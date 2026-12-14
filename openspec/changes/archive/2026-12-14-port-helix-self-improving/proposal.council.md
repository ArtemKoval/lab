# Council Notes: proposal.md

## Author Summary

The author draft carried the settled facts: the vendor copies at the pinned
commit, the trimmed venv requirements, the lab-owned CLI with six commands,
the agents registry with the asset layout, the human promotion gate, the two
lanes, the new skill, and pipeline step 8.5. The draft named the new
capability `self-improving-agents` and the modified capability
`intent-driven-harness`.

## Reviewer Challenges

- The requirements trim named `sentence-transformers` as ingestion-only. A
  lazy import in the framework proves the opposite.
- The smoke-lane promise clashed with the exclusion list. Thirteen upstream
  test modules import the excluded trees and fail at collection. The upstream
  `agents/` directory sat in no list.
- The Why premise said the lab keeps no record of agent outcomes. The handover
  issues and the agent-memory store contradict that absolute.
- The gate variable had no enforcement point in the text.
- The no-skip clause of step 8.5 collided with the fast-mode skip list.
- The Impact section omitted the CI workflow edit, although the coverage and
  ruff lists live there, and the workflow file is a protected gate path.
- The step 8.5 contract reused the word capability and named no record object.
- A mutable SQLite archive in version control had no justification.
- Minor: verify the pin date from the commit object, replace two words outside
  the approved set, name the test directories, and note the singular skill
  name against the plural capability name.

## Resolutions

- Accepted: `sentence-transformers` stays in the requirements file. The trim
  drops `instructor` and `pypdf`, and an import scan with a recorded method
  derives it.
- Accepted: the lane ignores the upstream modules that import the excluded
  trees, runs from `tools/helix/` as the working directory, and a lab-owned
  e2e test examines the gate variable. The upstream `agents/` directory joins
  the vendor list.
- Accepted: the Why premise now names the true gap: no measured record of
  agent versions, eval cases, rounds, and promotions exists, and no run
  consults or updates one.
- Accepted: the step 8.5 contract now names the written objects: the agent
  id, the task domain, and one outcome record per invocation.
- Accepted: step 8.5 runs in fast mode too.
- Accepted: the CI workflow and `pytest.ini` edits enter the text, and the
  implementation pull request carries the acknowledgment line.
- Accepted: round summaries and promotion records land as version-controlled
  JSON. The SQLite archive stays untracked runtime state.
- Accepted: the pin date is verified from the commit object, the wording uses
  approved verbs, the test directories are named, and the singular and plural
  names get a deliberate-difference sentence.
- Deferred: the import-layout conditions, the promoted artifact target per
  agent, and the promotion vocabulary go to `design.md`.

## Remaining Risks

- The upstream suite is not fully hermetic on the first lane run, because the
  embedding model download needs the network. The proposal states this
  download.
- The word-count margins in the dense bullets sit near the STE limit. Any
  later edit needs a recount through the mechanical gate before push.
