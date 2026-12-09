# Card Lighting Audit Rubric (`verified` Projects)

Disclosed reference for [`SKILL.md`](SKILL.md). Apply every check below whenever a PR adds a `status: "verified"` project or upgrades `wip → verified` in `data/cards.json`.

## 1. Open-source & accessibility

- Repository is publicly readable on GitHub, Gitee, or GitCode without login.
- Repository contains an explicit OSI-approved (or standard open-source) `LICENSE` file or clear license declaration.
- Code is genuinely present (not an empty placeholder repo, slide deck, or docs-only announcement).

## 2. Reproducible hardware & software setup

- README (or linked deploy guide) states concrete hardware and software conditions: target GPU/NPU model, card count, driver / SDK version (e.g., MUSA, CANN, DTK, SAIL), and framework version (e.g., vLLM, SGLang, PyTorch, Triton).
- Installation and execution steps are concrete enough for another developer with the same card to reproduce.

## 3. Real-hardware benchmark evidence

- At least one quantitative, real-hardware measurement exists in the repository (README, `benchmarks/`, or linked technical report).
- Every numeric claim copied into `data/cards.json` (`highlights[]`) matches the source repository's actual reported numbers and carries its test conditions (model, batch size / sequence length, precision, card count, baseline).
- Flag exaggerated marketing numbers, unattributed speedups without a stated baseline, or numbers absent from the linked repo as **Blockers**.

## 4. Scope accuracy & community vs. upstream boundary

- `summary`, `scope[]`, and `frameworks[]` accurately reflect what the repo actually implements (flag aspirational/roadmap features presented as shipped).
- Distinguish **community / ecosystem infra** (`projects[]`) from **vendor base SDKs** (`upstream[]`):
  - Acceptable in `projects[]`: independent community projects (`s5000-infra`, `s4000-infra`, `cycles_musa`, `z100-vllm`, `zw810e-infra`) or major open-source ecosystem hardware plugins/kernels (`vllm-ascend`, `vllm-sail`, `triton-ascend`, `tilelang-ascend`, `LMCache-Ascend`, `DeepInfer` / `FlashMLA`).
  - Belongs in `upstream[]` (does **not** light a card): vendor's own base PyTorch/CANN/MUSA/SAIL SDK forks or promotional mirrors without independent community verification. When borderline, escalate to maintainer (`NEEDS MANUAL CHECK`).
- If the card already has projects, confirm the PR describes whether the new entry complements or supersedes existing projects.

## 5. Metadata & date integrity

- `verifiedAt` is valid `YYYY-MM-DD` and not in the future.
- `links[]` point directly to relevant technical docs, benchmarks, or deployment guides (not generic homepages or expiring share URLs).
- If the PR also adds the author to `data/contributors.json`, confirm `name`, `role`, and `url` match the submitted card/project cleanly.
