# AGENTS.md — CNGPU Infra (`cngpu.org`)

Zero-dependency static site for **CNGPU Infra** (国产卡开源 Infra 社区, Chinese / domestic GPU open-source infrastructure community; unrelated to the CryptoNight-GPU mining algorithm).

## Context pointers

- **Adding or updating entries / submitting a contribution PR** (new card, new or `wip → verified` community project, upstream reference repo, organizer/organization/contributor/sponsor): read [`.agents/skills/cngpu-contribute/SKILL.md`](.agents/skills/cngpu-contribute/SKILL.md) first.
- **Reviewing a PR or auditing a card lighting request** (entry review, `verified` evidence audit, merge readiness): read [`.agents/skills/cngpu-review/SKILL.md`](.agents/skills/cngpu-review/SKILL.md) first.
- **Lighting review standards & human PR checklist**: read [`CONTRIBUTING.md`](CONTRIBUTING.md) and [`.github/pull_request_template.md`](.github/pull_request_template.md).
- **Schema rules**: [`scripts/validate_cards.py`](scripts/validate_cards.py) is the authoritative validator for `data/cards.json`.

## Source-of-truth boundaries

- **Canonical card/project/errata/baseline data**: maintained strictly in [`cngpu/cngpu-data`](https://github.com/cngpu/cngpu-data) (`cards/<id>.json`). **Do not hand-edit `data/cards.json` here** — regenerate it via `python3 scripts/sync_from_cngpu_data.py`.
- **Hand-edit sources in this site repo**: `data/contributors.json`, `index.html` / `contributors.html` (outside `<!-- SEO:* -->` markers), `style.css`, `main.js`, `contributors.js`, `404.html`, `robots.txt`, `scripts/`.
- **Generated artifacts** (produced strictly by `scripts/sync_from_cngpu_data.py` + `scripts/build_site.py`): `data/cards.json`, `data/.cngpu-data-sync.json`, `cards/<id>/index.html`, `cards/<id>/index.md`, `sitemap.xml`, `llms.txt`, `llms-full.txt`, and every `<!-- SEO:*:START -->` … `<!-- SEO:*:END -->` block in `index.html` and `contributors.html`.
- **Asset cache-busting**: `cngpu.org` sits behind Cloudflare, which caches CSS/JS/SVG for hours. `build_site.py` rewrites every `style.css` / `main.js` / `contributors.js` / `favicon.svg` reference in `index.html`, `contributors.html`, `404.html` and card pages to `/<file>?v=<content-hash>`. After editing any of those assets, rerun `python3 scripts/build_site.py` so the hashes update (`--check` fails otherwise).
- **PR scope split**:
  - Card / project / upstream / errata / baseline PRs: open in [`cngpu/cngpu-data`](https://github.com/cngpu/cngpu-data) (`cards/<id>.json`). **Do not hand-edit `data/cards.json` in `cngpu.github.io`** — CI rejects out-of-sync hand edits to `data/cards.json`.
  - Contributor-only PRs (`data/contributors.json`): edit only `data/contributors.json` and verify with `--check-build`; `.github/workflows/sync-seo.yml` automatically syncs generated static pages after merge to `main`.
  - Site, template, or generator PRs (`index.html`, `contributors.html`, `style.css`, `scripts/build_site.py`): run `python3 scripts/build_site.py` and commit the synchronized generated outputs so `--check` passes.

## Repository conventions

- **Zero dependencies**: use vanilla HTML/CSS/JS on the frontend and Python 3 stdlib in `scripts/`.
- **Card status derivation**: card lighting (`ready` / `wip` / `dark`) is computed solely from `projects[].status` (`verified` lights the card; `wip` marks in-progress). `upstream[]` holds official/upstream vendor repos for reference only and never lights a card.
- **Clean permanent URLs**: use root-relative paths for internal links (`/`, `/cards/<id>/`, `/contributors.html`) and clean `https://` external URLs stripped of expiring share/tracking parameters (`xsec_token`, `apptime`, `share_id`).
- **Commit hygiene**: keep commits atomic and scoped (separate data, generator/template, generated outputs, and docs/CI).

## Verification gates (required before done)

Run all checks and confirm exit code `0`:

```bash
python3 scripts/validate_cards.py data/cards.json
python3 -m json.tool data/contributors.json >/dev/null
python3 scripts/build_site.py --check-build
```

When modifying templates, styles, or `scripts/build_site.py`, also run:

```bash
python3 scripts/build_site.py --check
```
