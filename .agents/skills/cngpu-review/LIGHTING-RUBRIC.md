# Card Lighting Audit Rubric (Pointer to `cngpu/cngpu-data`)

The canonical audit rubric for card lighting (`status: "verified"`), errata/guard calibration, and live-silicon baselines now lives in **`cngpu/cngpu-data`**:

- **Canonical Rubric**: <https://github.com/cngpu/cngpu-data/blob/main/spec/LIGHTING-RUBRIC.md>
- **Maintainer Sync SOP**: <https://github.com/cngpu/cngpu-data/blob/main/MAINTAINERS.md>

Do **not** approve PRs that hand-edit generated `data/cards.json` in `cngpu.github.io`; redirect card/project PRs to [`cngpu/cngpu-data`](https://github.com/cngpu/cngpu-data) (`cards/<card-id>.json`).
