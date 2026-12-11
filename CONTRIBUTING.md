# 参与 CNGPU Infra / Contributing

CNGPU Infra 是一个面向国产 GPU / AI 加速卡的独立开源 Infra 社区。

> **单一数据源（Single Source of Truth）**：所有国产卡名录、点亮项目、已知坑（errata）、可复用能力索引与真机基线均统一维护在 **[`cngpu/cngpu-data`](https://github.com/cngpu/cngpu-data)**。本仓库里的 `data/cards.json` 是由 `scripts/sync_from_cngpu_data.py` 从 `cngpu/cngpu-data` 生成的构建产物，**点亮一张卡、新增卡片或补充项目请直接向 [`cngpu/cngpu-data`](https://github.com/cngpu/cngpu-data) 提 PR**；仅站点头像/赞助商（`data/contributors.json`）与前端/SEO 模板改动提在本仓库。
>
> **贡献者始终保留自己仓库的所有权**，无需将项目迁入 `cngpu` 组织。

## 五类常见贡献速查

| 贡献类型 | 目标仓库与文件 | 触发条件 / 效果 |
|---|---|---|
| **1. 新增或点亮社区 Infra 项目** | **[`cngpu/cngpu-data`](https://github.com/cngpu/cngpu-data)** → `cards/<id>.json` (`projects[]`) | `wip` 显示「适配中」；`verified` 经审核后同步点亮网站与 `cngpu-kit` |
| **2. 新增一张国产卡型号** | **[`cngpu/cngpu-data`](https://github.com/cngpu/cngpu-data)** → `cards/<id>.json` + `cards/index.json` | 星图新增节点，自动生成 `/cards/<id>/` 与 `.md` 页 |
| **3. 补充官方 / 上游参考仓库** | **[`cngpu/cngpu-data`](https://github.com/cngpu/cngpu-data)** → `cards/<id>.json` (`upstream[]`) | 展示在卡片「官方 / 上游」区，仅作参考，不参与点亮 |
| **4. 补充 Errata / 能力 / 真机 Baseline** | **[`cngpu/cngpu-data`](https://github.com/cngpu/cngpu-data)** → `cards/<id>/*.json` / `baselines/<id>/` | 同时服务 `cngpu-kit` CLI（`kb`/`cap`/`selftest`） |
| **5. 贡献者名录与网站前端改进** | 本仓 `data/contributors.json` · `index.html` / `style.css` / `main.js` / `scripts/` | 改善体验、SEO 与 Agent 可发现性 |

---

## 一、加入新条目的方式

### 1. 新增或点亮社区 Infra 项目（`cards[].projects[]`）

同一张卡可以挂多个项目，每个项目写清**负责什么方向**（例如推理加速、算子、KV Cache、多卡通信、仿真、诊断工具），与已有项目互补即可，无需合并。

卡的状态由其 `projects` 自动决定：

| 卡的状态 | 判定条件 |
|---|---|
| 🔥 已点亮（`ready`） | 至少 1 个项目为 `status: "verified"` |
| 🛠 适配中（`wip`） | 无 `verified`，但至少 1 个项目为 `status: "wip"` |
| 🌑 待点亮（`dark`） | `projects` 为空列表 `[]` |

在 **[`cngpu/cngpu-data`](https://github.com/cngpu/cngpu-data)** 的 `cards/<card-id>.json` 中找到目标卡（若不存在先按「2. 新增一张国产卡」添加），向 `projects` 追加一项：

```json
{
  "name": "your-infra",
  "repo": "https://github.com/you/your-infra",
  "maintainers": ["you"],
  "status": "wip",
  "summary": "一两句话：这个项目在这张卡上解决什么问题（10–160 字）。",
  "scope": ["推理加速", "融合算子"],
  "frameworks": ["vLLM"],
  "highlights": ["关键真机实测数据，附模型、卡数、精度与吞吐/加速比"],
  "links": [{ "label": "技术文档", "url": "https://..." }]
}
```

| 字段 | 必填 | 约束（由 `scripts/validate_cards.py` 强制校验） |
|---|---|---|
| `name` | ✓ | 项目名称 |
| `repo` | ✓ | `https://github.com/<owner>/<repo>`（也接受 `gitee.com` / `gitcode.com`），同卡不可重复 |
| `maintainers` | ✓ | 非空列表，填合法 GitHub 用户名（不要带 `@`） |
| `status` | ✓ | `wip`（适配中）或 `verified`（申请点亮） |
| `verifiedAt` | `verified` 时必填 | `YYYY-MM-DD`，不能是未来日期；`wip` 项目不可填写 |
| `summary` | ✓ | 10–160 字，说清解决什么问题 |
| `scope` | ✓ | 1–10 个负责方向标签 |
| `frameworks` | 可选 | 最多 12 个支持的框架/工具链 |
| `highlights` | 可选 | 最多 8 条真机实测结果（注明测试条件） |
| `links` | 可选 | 额外文档/博客/基准链接，每项仅含 `label` 与 `https://` `url` |

**点亮审核标准（`status: "verified"`）**：

1. **开源可访问**：公开仓库且包含明确开源许可证（LICENSE）。
2. **真卡可复现**：README 写明硬件型号、卡数、驱动 / SDK 与框架版本，以及完整安装运行步骤。
3. **真实基准数据**：至少提供 1 项真机实测数据，并附复现命令、脚本或基准报告链接。
4. **定位清晰**：`summary` 与 `scope` 准确反映范围；若同卡已有项目，在 PR 中说明互补或替代关系。

> 还在开发中的项目可先提交 `status: "wip"` 占坑并吸引协作；完成实测后再提 PR 升级为 `verified` 并补上 `verifiedAt`。

---

### 2. 新增一张国产卡（`cards[]`）

星图上还没有你要适配的国产 GPU / NPU / AI 加速卡时，可直接向 **[`cngpu/cngpu-data`](https://github.com/cngpu/cngpu-data)** 提 PR 新增 `cards/<card-id>.json` 并将 `<card-id>` 追加到 `cards/index.json`，或先开一个 [「点亮一张卡 / 提议新增」Issue](https://github.com/cngpu/cngpu-data/issues/new/choose)：

```json
{
  "id": "vendor-model",
  "vendor": "厂商中文名",
  "vendorEn": "Vendor English Name",
  "model": "型号",
  "arch": "软件栈 · 架构/显存等备注",
  "projects": []
}
```

- `id` 仅允许小写字母、数字和连字符（匹配 `^[a-z0-9]+(-[a-z0-9]+)*$`），全表唯一。
- `id` 合入后将自动对应：
  - 独立详情页：`https://cngpu.org/cards/<id>/`
  - AI Agent Markdown 镜像：`https://cngpu.org/cards/<id>/index.md`
  - 星图弹窗锚点：`https://cngpu.org/#<id>`

---

### 3. 补充官方 / 上游参考项目（`cards[].upstream[]`）

用于收录厂商官方或上游维护的底座仓库（如 `torch_musa`、`torch_npu`、`pytorch-for-sail`、`vllm-musa`），帮助开发者快速定位基础软件栈。**`upstream` 仅作参考，不参与卡片点亮，也不走社区审核标准。** 每张卡最多 16 项：

```json
{
  "name": "torch_musa",
  "repo": "https://github.com/MooreThreads/torch_musa",
  "summary": "10–160 字说明该上游仓库的作用。",
  "scope": ["PyTorch 后端"]
}
```

---

### 4. 加入贡献者 / 生态组织 / 共建伙伴（`data/contributors.json`）

当你向星图合入首个社区项目（或持续维护生态仓库）时，可以在同一 PR 或单独 PR 中更新 `data/contributors.json`：

- `individuals[]`（个人贡献者）：

```json
{
  "name": "your-handle",
  "role": "卡型号 · 项目名",
  "url": "https://github.com/your-handle",
  "linkLabel": "GitHub",
  "avatar": "https://github.com/your-handle.png?size=128"
}
```

- `organizations[]`（开源组织与生态项目）：包含 `name`、`kind`、`summary`、`url`、`avatar`、`tags`。
- `sponsors[]`（共建伙伴公司，页面显示为「共建伙伴」）：包含 `name`、`tagline`、`summary`、`url`、`avatar`、`linkLabel`（需维护者确认）。
- **链接规范**：所有 `url` 与 `avatar` 必须使用 `https://`，保持干净永久链接，去除一次性追踪或时效参数（如 `xsec_token`、`apptime`、`share_id` 等）。

---

## 二、提交贡献的完整流程

### 方式 A：先认领再适配（推荐给准备点亮暗卡的开发者）

1. **开认领 Issue**：前往 [`cngpu/cngpu-data` Issues](https://github.com/cngpu/cngpu-data/issues/new/choose) 说明目标卡、硬件/软件环境和计划方向，避免重复造轮子。
2. **开发与实测**：参考 [s5000-infra](https://github.com/cngpu/s5000-infra) 的结构推进（环境体检 → 补缺失算子 → 框架补丁 → 真机基准），公开代码与复现脚本。
3. **提交 PR 登记**：按下方「方式 B」向 **[`cngpu/cngpu-data`](https://github.com/cngpu/cngpu-data)** 提交 PR（编辑 `cards/<card-id>.json`）；如需加入网站贡献者页，可单独在本仓编辑 `data/contributors.json`。

### 方式 B：直接提交 Pull Request

- **卡片 / 项目 / 上游 / Errata / 能力 / Baseline（请提在 `cngpu/cngpu-data`）**：
  1. Fork [`cngpu/cngpu-data`](https://github.com/cngpu/cngpu-data) 并切出分支（如 `feat/add-mlu590-vllm`）。
  2. 编辑 `cards/<card-id>.json`（新增卡片时同时更新 `cards/index.json`）。
  3. 本地运行 `python3 scripts/validate.py`，确认输出 `OK` 后发起 PR。维护者（`@spyzss`）按 [`spec/LIGHTING-RUBRIC.md`](https://github.com/cngpu/cngpu-data/blob/main/spec/LIGHTING-RUBRIC.md) 审核合入后，站点会自动同步更新。
- **仅改网站贡献者名录（`data/contributors.json`）或前端/SEO 模板（提在本仓 `cngpu/cngpu.github.io`）**：
  1. **严禁手改 `data/cards.json`**（它是从 `cngpu/cngpu-data` 自动生成的构建产物，手改会被 CI 拦下且会被后续同步覆盖）。
  2. 本地运行校验：

```bash
python3 -m json.tool data/contributors.json >/dev/null  # 校验 contributors.json 语法
python3 scripts/build_site.py --check-build             # 试构建静态卡片页、sitemap 与 llms.txt
```

  3. 发起 PR 并填写 `.github/pull_request_template.md`；合入 `main` 后 `sync-seo.yml` 会自动同步静态页面与 `llms*.txt`。

---

## 三、本地预览与静态产物调试

```bash
python3 -m http.server 8000     # 本地预览 http://localhost:8000
python3 scripts/build_site.py   # 可选：在本地预览新生成的 /cards/<id>/、sitemap.xml 与 llms.txt
python3 scripts/build_site.py --check  # 检查静态产物是否与 data/*.json 完全同步
```
