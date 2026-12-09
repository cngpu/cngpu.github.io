<!-- 提交 / 更新条目请先读 CONTRIBUTING.md；AI Agent 请读 AGENTS.md -->

## 这个 PR 做什么

- 类型：<!-- 新增社区项目 / 申请点亮（wip → verified）/ 更新项目信息 / 新增国产卡 / 补充官方上游仓库 / 加入贡献者名单 / 网站或脚本改动 -->
- 卡：<!-- 例如 mtt-s5000（如适用） -->
- 项目 / 条目：<!-- 例如 s5000-infra 或贡献者 ID -->

## 改动说明 / 项目负责什么

<!-- 一两句话说清解决的问题；若同一张卡已有其他项目，请说明是互补还是替代关系 -->

## 自查清单

- [ ] 本地跑过 `python3 scripts/validate_cards.py data/cards.json`，输出 `OK`
- [ ] 本地跑过 `python3 -m json.tool data/contributors.json >/dev/null`（如改动了贡献者数据）
- [ ] 本地跑过 `python3 scripts/build_site.py --check-build`，确认静态卡片页、sitemap 与 llms.txt 构建通过
- [ ] 所有外部链接均为干净的 `https://` 永久链接（无临时分享 token / 追踪参数）
- [ ] 仓库公开，带开源许可证（提交社区项目时勾选）
- [ ] README 写清环境（卡型号、卡数、驱动 / SDK、框架版本）和上手步骤（提交社区项目时勾选）
- [ ] 申请点亮（`verified`）时：至少一项真机实测数据，附可复现的命令或脚本

## 实测数据与复现方式（申请点亮时必填）

<!-- 关键数字 + 测试条件（模型、卡数、精度）+ 复现命令或仓库内 benchmark 文档链接 -->
