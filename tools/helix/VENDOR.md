# Vendor provenance: Helix framework

This file records where the code under `tools/helix/` came from and how
the copy was made. The vendor discipline lives in ADR 0024.

## Source

- Repository: `github.com/cxbxmxcx/self-improving-agents`
- Pin: `16283a8455683b297b0904457466ec1ce8f84c98`
- Pin date: 2026-11-14 22:27:41 -0600
- Pin subject: `Metacognition: fix the lint step (#4)`
- License: Apache-2.0. The upstream `LICENSE` file sits beside this file.

## Copies

Four trees are copied from the pin, byte-identical:

| Upstream tree | Copy path | Purpose |
| --- | --- | --- |
| `helix/` | `tools/helix/helix/` | the framework package |
| `helix_web/` | `tools/helix/helix_web/` | the Observatory package |
| `agents/` | `tools/helix/agents/` | the example agents |
| `tests/` | `tools/helix/upstream_tests/` | the spec-conformance suite |

The verification command and its verdict from the copy run:

```
diff -r <clone>/helix      tools/helix/helix          # no differences
diff -r <clone>/helix_web  tools/helix/helix_web      # no differences
diff -r <clone>/agents     tools/helix/agents         # no differences
diff -r <clone>/tests      tools/helix/upstream_tests # no differences
```

The copy trees carry no lab-owned file. The lab-owned files sit at the
vendor root (`helix_lab.py`, `agents.json`, `lab_agents/`, `README.md`,
`VENDOR.md`, `LICENSE`, `requirements.txt`) and stay outside every copy.

## Cut list

The upstream directories below stay out of the vendor copy:

- `chapters/`, `chapter_appendices/` — book chapter scripts, not framework
- `metacognition/` — the side-project harness, installable upstream
- `ingestion/` — the PDF-to-Lance pipeline for the book corpus
- `data/` — the shipped LanceDB corpus
- root files: upstream `README.md`, `SPEC.md`, `DESIGN_NOTES.md`,
  `pyproject.toml`, `conftest.py`, `.claude/`, `.github/`, `.vscode/`,
  dotfiles, and `helix_web` runtime data stay out. The root
  `requirements.txt` enters in adapted form (see the trim section).

## Requirements trim

`requirements.txt` holds the upstream root requirements minus the
packages that no vendored file imports. The trim method is an import
scan over the four copies:

```
grep -rhoE '^[[:space:]]*(import|from) [a-zA-Z_0-9]+' <copy trees> \
  | sed -E 's/ *(from|import) ([a-zA-Z_0-9]+).*/\2/' | sort -u
```

Scan result against the upstream list:

- Dropped: `instructor` (zero references in the copies) and `pypdf`
  (imported only by the excluded `ingestion/` tree).
- Kept despite an upstream grouping: `sentence-transformers`. The
  framework imports it lazily at `helix/memory/episodic.py` and
  `helix/retrieval/index.py`; a top-level import scan alone would miss
  both, so the scan reads indented imports too.

## Upstream suite exclusions

The vendor smoke lane ignores upstream test modules that import an
excluded upstream tree. The ignore set at the copy run:

- `test_ch05_memory_harness.py`, `test_ch05_traffic.py`,
  `test_ch06_legacy_scaffold.py`, `test_studio_memory_walkthrough.py`
  (import `chapter_appendices`)
- `test_ch06_learner_search.py`, `test_ch06_learning_search.py`,
  `test_ch06_reasoning_floor.py`, `test_ch07_calendar_desk.py`,
  `test_ch07_copy_check.py`, `test_ch07_listings.py`,
  `test_ch07_mechanism_runtime.py`, `test_ch07_seed_mechanisms.py`
  (import `chapters`)

`test_revenue.py` imports `agents.revenue`, which the vendor carries, so
it stays in the lane. Every future exclusion needs a recorded reason in
this file. The lane keeps one upstream behavior note: a first run
downloads the embedding model that the upstream README documents.

## Update rule

A vendor update rides a new port change with a new pin. The update
repeats the copy, the diff verdict, the import scan, and the exclusion
review, and it records the new pin here.
