---
name: cngpu-contribute
description: Add or update CNGPU Infra registry entries (new domestic GPU card, community infra project or wip-to-verified lighting upgrade, official upstream reference repo, contributor/organization/sponsor) and prepare a validated contribution PR.
---

Workflow for adding or updating entries in CNGPU Infra (`cngpu.org`) and submitting a clean Pull Request.

Read [`ENTRY-SCHEMAS.md`](ENTRY-SCHEMAS.md) for the exact JSON template and field limits of the branch you are executing.

## Step 1 — Classify the branch and inspect current data

Identify which branch(es) apply, then read the current source file before editing:

- **New GPU / NPU card**: `data/cards.json` → `cards[]` (group adjacent to other cards from the same `vendor`).
- **Community infra project (new `wip`, new `verified`, or `wip → verified` upgrade)**: `data/cards.json` → `cards[].projects[]`.
- **Official / upstream reference repo** (informational only; never lights a card): `data/cards.json` → `cards[].upstream[]`.
- **Contributor, ecosystem org, or sponsor**: `data/contributors.json` → `individuals[]` / `organizations[]` / `organizers[]` / `sponsors[]`.

**Done when**: target card `id` (or new kebab-case `id`), vendor position, and absence of duplicate `id` or duplicate normalized `repo` URLs are confirmed against live `data/*.json`.

## Step 2 — Verify evidence and link hygiene

Check every required field for the chosen branch in [`ENTRY-SCHEMAS.md`](ENTRY-SCHEMAS.md):

- Confirm `repo` matches `https://(github.com|gitee.com|gitcode.com)/<owner>/<repo>` and is publicly reachable.
- For `status: "verified"`, confirm open-source license, documented hardware/SDK/framework setup, at least one real-hardware benchmark highlight with test conditions (model, card count, precision), and `verifiedAt` in `YYYY-MM-DD` (today or earlier). Ask the user for any missing verified fact; record only verifiable claims.
- Keep `maintainers` as bare GitHub usernames (no `@`).
- Use clean, permanent `https://` URLs everywhere; strip temporary tracking/share query parameters (`xsec_token`, `apptime`, `share_id`).

**Done when**: every required field has a verified value and every external link is clean `https://`.

## Step 3 — Edit source-of-truth JSON

Apply the minimal diff to `data/cards.json` and/or `data/contributors.json`:

- On data-only contribution PRs, edit only `data/*.json`. Merging to `main` triggers `.github/workflows/sync-seo.yml` to regenerate `/cards/<id>/`, `sitemap.xml`, `llms.txt`, and `llms-full.txt` automatically.
- If the user explicitly asks to preview or commit regenerated static pages locally, run `python3 scripts/build_site.py` after editing.

**Done when**: `git diff` shows only the intended entry additions/updates with valid 2-space JSON formatting.

## Step 4 — Run all verification gates

Run every check and fix any reported issue until all exit `0`:

```bash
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
