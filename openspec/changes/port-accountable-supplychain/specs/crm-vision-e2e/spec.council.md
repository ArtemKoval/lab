# Council Notes: crm-vision-e2e spec

## Author Summary

The spec pins the lane's gating, capture set, rubric contract, verdict
handling, report, and call budget, with the default run hermetic.

## Reviewer Challenges

- The skip scenario pinned a default run, and the config ignore sets
  collect no vision test there, so the scenario could not hold.
- The capture set named `VISION_SHOTS_DIR`, and the docs capture rode the
  gated lane, so a keyless host could not produce the docs screenshots.
- The STE gate banned the prose word `check`, and the rubric wording
  carried it.

## Resolutions

- Accepted: the requirement pins the supplychain-run skip, and a
  default-run scenario pins the empty collected set.
- Accepted: the lane captures into the e2e results folder, and the docs
  captures come from the flow spec's `WIKI_SHOTS_DIR` mode with no key.
- Accepted: the rubric wording now reads `rule set`.

## Remaining Risks

- The verdict rides the model's judgment, so the lane stays opt-in, and
  the rubric wording keeps the calls small.
