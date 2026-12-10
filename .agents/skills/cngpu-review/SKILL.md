---
name: cngpu-review
description: Review CNGPU Infra pull requests and audit card lighting (new verified project or wip-to-verified upgrade) claims for schema validity, open-source license, real-hardware reproducibility, link hygiene, and merge readiness.
---

Workflow for reviewing pull requests on CNGPU Infra (`cngpu.org`) and auditing card lighting requests.

When the PR introduces a new `status: "verified"` project or upgrades `wip → verified`, read [`LIGHTING-RUBRIC.md`](LIGHTING-RUBRIC.md) and apply every criterion.

## Step 1 — Inspect the PR diff and classify scope

Fetch or inspect the PR metadata, description, and full diff (`gh pr view <num>`, `gh pr diff <num>`, or local `git diff main...HEAD`). Classify every modified file into its branch:

- **Hand-edited `data/cards.json` in `cngpu.github.io`** (NOT a sync PR matching `cngpu/cngpu-data@main`): immediately flag as a **Blocker** and redirect the contributor to open the PR in [`cngpu/cngpu-data`](https://github.com/cngpu/cngpu-data) (`cards/<id>.json`).
- **Canonical data PR in `cngpu/cngpu-data`** (`cards/<id>.json`, `errata.json`, `capabilities.json`, `baselines/`): apply [`cngpu/cngpu-data/spec/LIGHTING-RUBRIC.md`](https://github.com/cngpu/cngpu-data/blob/main/spec/LIGHTING-RUBRIC.md) and confirm `python3 scripts/validate.py` passes.
- **Contributor-only PR** (`data/contributors.json`): confirm generated files (`cards/`, `sitemap.xml`, `llms*.txt`, `<!-- SEO:* -->` blocks) are untouched unless intentionally synced and passing `--check`.
- **Lighting claim** (`status: "verified"` added or upgraded from `wip`): trigger [`LIGHTING-RUBRIC.md`](LIGHTING-RUBRIC.md).
- **New card / upstream / contributor entry**: confirm correct vendor grouping, unique `id`, unique normalized `repo`, and reference-only placement for `upstream[]`.
- **Site, template, or generator PR** (`index.html`, `contributors.html`, `style.css`, `main.js`, `contributors.js`, `scripts/`): confirm zero-dependency rules, root-relative internal links, and synchronized generated artifacts.

**Done when**: every changed file is accounted for and any out-of-scope or hand-edited generated file is flagged.

## Step 2 — Run automated verification gates

Run all checks locally against the PR branch and capture exact exit codes:

```bash
# In cngpu/cngpu-data:
python3 scripts/validate.py

# In cngpu/cngpu.github.io:
python3 scripts/sync_from_cngpu_data.py --check   # when data/cards.json is modified
python3 scripts/validate_cards.py data/cards.json
python3 -m json.tool data/contributors.json >/dev/null
python3 scripts/build_site.py --check-build
```

When templates, styles, scripts, or generated outputs are touched in the PR, also run:

```bash
python3 scripts/build_site.py --check
```

**Done when**: every applicable gate has been executed and its actual pass/fail output recorded.

## Step 3 — Audit evidence, repositories, and links

Inspect every added or modified entry exhaustively:

- **URL reachability & hygiene**: verify every new `repo`, `links[].url`, `contributors[].url`, and `avatar` uses clean `https://`, resolves without 404/auth walls, and has no temporary share/tracking parameters (`xsec_token`, `apptime`, `share_id`).
- **Maintainer & attribution check**: verify listed GitHub handles exist and plausibly correspond to the repo owner/maintainers (or official org for upstream ecosystem plugins like `vllm-project`).
- **Lighting audit** (for `status: "verified"`): fetch the target repository's README, LICENSE, and benchmark docs/scripts, and grade every criterion in [`LIGHTING-RUBRIC.md`](LIGHTING-RUBRIC.md). Mark any claim that cannot be verified from public repo evidence as `unverified` rather than passing it on trust.
- **Complementarity check**: when the card already has projects, confirm the PR explains how the new project complements or differs from existing ones without duplicating the same repo.

**Done when**: every modified entry and external URL has an evidence-backed pass, fail, or unverified status.

## Step 4 — Issue structured verdict and review draft

Group findings by severity:

- **Blocker** (must resolve before merge): failed validation/build gate, private or missing repo, missing open-source license, unsubstantiated or fabricated benchmark highlights, vendor-official base repo misfiled as a `verified` community project, broken or expiring tracking URL, or unsynced generated files on a site/script PR.
- **Suggestion** (non-blocking polish): sharper `summary`, missing `frameworks` or benchmark `links`, tighter test conditions in `highlights`, or optional `data/contributors.json` addition.

Choose one explicit verdict matching the findings:

- **`APPROVE`**: zero blockers and all applicable rubric checks pass.
- **`REQUEST CHANGES`**: one or more blockers found; list each with exact file/field and concrete fix.
- **`NEEDS MANUAL CHECK`**: zero deterministic blockers, but network/access limits or hardware-only claims prevent remote verification; state exactly what the maintainer must spot-check.

Provide a ready-to-post PR review comment (matching the PR's language, default Chinese) covering verdict, blockers with fixes, suggestions, and what was verified.

**Done when**: verdict matches the highest-severity finding, every blocker states a concrete fix, and no unverified claim is marked passed.
