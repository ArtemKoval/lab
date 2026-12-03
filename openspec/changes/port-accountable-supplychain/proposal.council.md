# Council Notes: proposal.md

## Author Summary

The author round kept the working draft and added the decided specifics:
the manifest pins, the engine type constraints, the self-improvement
wiring, the board exclusion, and the vision lane gating. The primary
reconciled the author draft, kept one key surface, and dropped the
workers-file Impact line.

## Reviewer Challenges

- The design named the gate variable `VISION_E2E`, while the proposal and
  the specs named `CRM_VISION_E2E`.
- The skip scenario pinned a default run, and the config ignore sets
  collect no vision test there, so the scenario could not hold.
- The capability promised the funnel case types, and no spec SHALL named
  them.
- The docs capture rode the gated lane, so a keyless host could not
  complete the docs task.
- The author proposed a second key surface, `CRM_VISION_API_KEY`.
- The author added a supplychain workers entry to the e2e workers file.

## Resolutions

- Accepted: the design now names `CRM_VISION_E2E=1`.
- Accepted: the lane requirement pins the supplychain-run skip, and a
  default-run scenario pins the empty collected set.
- Accepted: the seed requirement pins `release`, `expedite`, and
  `backorder`.
- Accepted: the docs screenshots come from the flow spec's
  `WIKI_SHOTS_DIR` capture, with no key.
- Rejected: the second key surface, and one key surface stays. The
  operator later named it: `ZAI_API_KEY` on the z.ai path, so the final
  artifacts carry that key.
- Rejected: the workers-file edit. The file reads the pack seed
  generically, and the reviewer verified it.

## Remaining Risks

- The vision verdict rides the model's judgment, so the lane stays opt-in
  and local-only.
- A keyless merge leaves the lane's skip record as the only evidence, and
  the handover issue carries it.
