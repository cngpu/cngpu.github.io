# CNGPU Infra Entry Schemas

Disclosed reference for [`SKILL.md`](SKILL.md). Canonical card/project schemas and validation live in **[`cngpu/cngpu-data`](https://github.com/cngpu/cngpu-data)** (`spec/schemas/` & `scripts/validate.py`).

## 1. New Card (`cngpu/cngpu-data` → `cards/<id>.json` + `cards/index.json`)

```json
{
  "id": "vendor-model",
  "vendor": "厂商中文名",
  "vendorEn": "Vendor English Name",
  "model": "型号",
  "arch": "软件栈 · 架构 / 显存备注",
  "projects": []
}
```

- Allowed keys: `id`, `vendor`, `vendorEn`, `model`, `arch`, `projects`, optional `upstream`.
- `id`: `^[a-z0-9]+(-[a-z0-9]+)*$`, unique across all cards. Becomes `/cards/<id>/`, `/cards/<id>/index.md`, and `/#<id>`.
- Place adjacent to existing cards from the same `vendor`.

## 2. Community Infra Project (`cngpu/cngpu-data` → `cards/<id>.json` `projects[]`)

```json
{
  "name": "project-name",
  "repo": "https://github.com/owner/repo",
  "maintainers": ["github-username"],
  "status": "verified",
  "verifiedAt": "2026-12-09",
  "summary": "10–160 字说明该项目在这张卡上解决的核心问题与能力范围。",
  "scope": ["推理加速", "融合算子"],
  "frameworks": ["vLLM", "PyTorch"],
  "highlights": [
    "具体真机实测结果（注明模型、卡数、精度、吞吐或加速比）"
  ],
  "links": [
    { "label": "技术长文或基准报告", "url": "https://example.com/post" }
  ]
}
```

- Required keys: `name`, `repo`, `maintainers`, `status`, `summary`, `scope`.
- Optional keys: `verifiedAt` (required when `status == "verified"`; omit when `status == "wip"`), `frameworks` (max 12), `highlights` (max 8), `links`.
- `status`: `"verified"` (lights the card) or `"wip"` (marks card as in-progress).
- `repo`: `https://(github.com|gitee.com|gitcode.com)/<owner>/<repo>`, unique within the same card.
- `maintainers`: non-empty list of valid GitHub usernames matching `^[A-Za-z0-9](?:[A-Za-z0-9-]{0,38})$` (no `@`).
- `summary`: 10–160 characters.
- `scope`: 1–10 items.
- `links[]`: exact keys `{"label", "url"}`, `url` must start with `https://`.

## 3. Official / Upstream Reference (`cngpu/cngpu-data` → `cards/<id>.json` `upstream[]`)

```json
{
  "name": "repo-name",
  "repo": "https://github.com/vendor/repo-name",
  "summary": "10–160 字说明该官方/上游仓库的定位与用途。",
  "scope": ["PyTorch 后端"]
}
```

- Max 16 entries per card; `repo` unique within `upstream[]`.
- Required keys: `name`, `repo`, `summary`; optional `scope` (max 6).
- Reference-only: never lights a card.

## 4. Contributors / Organizations / Sponsors (`data/contributors.json`)

### Individual contributor (`individuals[]`)

```json
{
  "name": "github-handle",
  "role": "卡型号 · 项目名",
  "url": "https://github.com/github-handle",
  "linkLabel": "GitHub",
  "avatar": "https://github.com/github-handle.png?size=128"
}
```

- Omit `avatar` and set `"initials": "XX"` if no public avatar image exists.

### Ecosystem organization (`organizations[]`)

```json
{
  "name": "Org Name",
  "kind": "定位标签（如 推理引擎社区 / GPU 编译器）",
  "summary": "一两句话说明对国产卡开源生态的贡献。",
  "url": "https://example.org/",
  "avatar": "https://github.com/org.png?size=128",
  "tags": ["关键项目", "方向"]
}
```

### Sponsor (`sponsors[]`)

```json
{
  "name": "Sponsor Name",
  "tagline": "算力与社区赞助",
  "summary": "简短致谢说明。",
  "url": "https://example.com/",
  "avatar": "https://example.com/logo.png",
  "linkLabel": "访问官网"
}
```

- Keep every `url` and `avatar` on clean `https://` without expiring share/tracking query params.
