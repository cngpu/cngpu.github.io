---
name: cngpu-contribute
description: Add or update CNGPU Infra registry entries (new domestic GPU card, community infra project or wip-to-verified lighting upgrade, official upstream reference repo, contributor/organization/sponsor) and prepare a validated contribution PR.
---

Workflow for adding or updating entries in CNGPU Infra (`cngpu.org`) and submitting a clean Pull Request.

Read [`ENTRY-SCHEMAS.md`](ENTRY-SCHEMAS.md) for the exact JSON template and field limits of the branch you are executing.

## Step 1 — Classify the branch and inspect current data

Identify which branch(es) apply, then edit the canonical repository:

- **New GPU / NPU card, community infra project (`wip` / `verified`), or official upstream reference repo**: edit **`cngpu/cngpu-data`** → `cards/<card-id>.json` (and `cards/index.json` for a new card) and open the PR against [`cngpu/cngpu-data`](https://github.com/cngpu/cngpu-data). Do **not** hand-edit generated `data/cards.json` in `cngpu.github.io`!
- **Contributor, ecosystem org, or sponsor**: edit `cngpu.github.io` → `data/contributors.json` → `individuals[]` / `organizations[]` / `organizers[]` / `sponsors[]`.

**Done when**: target card `id` (or new kebab-case `id`), vendor position, and absence of duplicate `id` or duplicate normalized `repo` URLs are confirmed against live `data/*.json`.

## Step 2 — Verify evidence and link hygiene

Check every required field for the chosen branch in [`ENTRY-SCHEMAS.md`](ENTRY-SCHEMAS.md):

- Confirm `repo` matches `https://(github.com|gitee.com|gitcode.com)/<owner>/<repo>` and is publicly reachable.
- For `status: "verified"`, confirm open-source license, documented hardware/SDK/framework setup, at least one real-hardware benchmark highlight with test conditions (model, card count, precision), and `verifiedAt` in `YYYY-MM-DD` (today or earlier). Ask the user for any missing verified fact; record only verifiable claims.
- Keep `maintainers` as bare GitHub usernames (no `@`).
- Use clean, permanent `https://` URLs everywhere; strip temporary tracking/share query parameters (`xsec_token`, `apptime`, `share_id`).

**Done when**: every required field has a verified value and every external link is clean `https://`.

## Step 3 — Edit source-of-truth JSON in the right repository

- **Card / project / upstream changes**: edit `cards/<card-id>.json` (and `cards/index.json` for a new card) in **`cngpu/cngpu-data`**, validate with `python3 scripts/validate.py`, and open the PR against [`cngpu/cngpu-data`](https://github.com/cngpu/cngpu-data). **Never hand-edit `data/cards.json` in `cngpu.github.io`** (CI rejects it and sync overwrites it).
- **Contributor directory changes**: edit only `data/contributors.json` in `cngpu.github.io`. Merging to `main` triggers `.github/workflows/sync-seo.yml` to regenerate static pages automatically.

**Done when**: `git diff` shows only the intended canonical entry additions/updates with valid 2-space JSON formatting.

## Step 4 — Run all verification gates

Run every check in the target repository until all exit `0`:

```bash
# In cngpu/cngpu-data (cards / projects / errata / baselines):
python3 scripts/validate.py

# In cngpu/cngpu.github.io (contributors / frontend / sync PRs):
python3 scripts/validate_cards.py data/cards.json
python3 -m json.tool data/contributors.json >/dev/null
python3 scripts/build_site.py --check-build
```

If generated static files were also updated locally, additionally verify:

```bash
python3 scripts/build_site.py --check
```

**Done when**: all commands exit `0` with `OK`.

## Step 5 — Commit and prepare PR description

- Create an atomic commit with a scoped conventional message:
  - Card: `feat(cards): add <vendor> <model> (<id>)`
  - Project: `feat(<card-id>): add <project-name> [wip|verified] project`
  - Upstream: `feat(<card-id>): add <repo-name> upstream reference`
  - Contributor: `docs(contributors): add <name> to contributors`
- When opening or drafting a PR, fill every section of `.github/pull_request_template.md`: entry type, card `id`, project scope (and whether it complements or replaces existing projects on the same card), completed checklist, and reproducible benchmark commands/links for `verified` requests.

**Done when**: commit is clean, working tree has no unintended files, and PR summary covers all template sections.
