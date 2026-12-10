<!-- ⚠️ 点亮卡片 / 新增国产卡 / 更新项目列表请直接向 https://github.com/cngpu/cngpu-data 提 PR！ -->
<!-- 本仓的 data/cards.json 是由 scripts/sync_from_cngpu_data.py 自动生成的产物，手改会被 CI 拦截。 -->

## 这个 PR 做什么

- 类型：<!-- 贡献者名单更新（data/contributors.json）/ 从 cngpu-data 同步数据 / 网站前端、样式或构建脚本改动 -->
- 涉及文件：<!-- 例如 data/contributors.json、style.css、scripts/build_site.py -->

## 改动说明

<!-- 一两句话说清改动内容；如果是点亮卡片或新增国产卡项目，请移步 https://github.com/cngpu/cngpu-data 提交 PR -->

## 自查清单

- [ ] 我没有手改 `data/cards.json`（或本 PR 为由 `scripts/sync_from_cngpu_data.py` 生成的同步 PR，已通过 `--check`）
- [ ] 本地跑过 `python3 -m json.tool data/contributors.json >/dev/null`（如改动了贡献者数据）
- [ ] 本地跑过 `python3 scripts/build_site.py --check-build`，确认静态卡片页、sitemap 与 llms.txt 构建通过
- [ ] 修改模板/样式/脚本时已运行 `python3 scripts/build_site.py` 并通过 `--check`
- [ ] 所有外部链接均为干净的 `https://` 永久链接（无临时分享 token / 追踪参数）
