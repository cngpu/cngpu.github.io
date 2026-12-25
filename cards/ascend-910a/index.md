# 华为昇腾 Ascend 910A (Huawei Ascend) — Open-Source Infra

> Part of **CNGPU Infra** (Domestic / Chinese GPU Open-Source Infrastructure Community, https://cngpu.org/).

- **Card ID**: `ascend-910a`
- **Vendor**: 华为昇腾 (Huawei Ascend)
- **Model**: Ascend 910A
- **Architecture / Stack**: CANN · Atlas A1
- **Community Status**: 已点亮 (Lit (Verified))
- **Canonical Page**: https://cngpu.org/cards/ascend-910a/
- **Last Updated**: 2026-12-16

## Verified / Community Infra Projects

### qwen-image-ascend [verified (2026-12-16)]

- **Repository**: https://github.com/sentcat7/qwen-image-ascend
- **Maintainers**: [@sentcat7](https://github.com/sentcat7)
- **Scope**: 图片生成, 参考图编辑, 模型适配
- **Frameworks**: PyTorch, torch_npu, Diffusers
- **Summary**: Qwen-Image 2.1 的昇腾 910A 社区适配，提供文生图、参考图编辑及可选双卡编码器部署，包含依赖校验、干净环境验收和实测记录。
- **Verified Benchmarks & Highlights**:
  - DiT 使用 NPU fp16，文本/视觉编码器可使用独立 NPU，VAE 使用 CPU fp32
  - 2026-12-16 在干净 Python 3.11 虚拟环境通过依赖校验及端到端文生图/参考图编辑验收（8×Ascend 910A、CANN 9.1.0、torch 2.7.1 + torch_npu 2.7.1.post8、diffusers 0.43.0）
- **Further Reading**: [干净环境验收记录](https://github.com/sentcat7/qwen-image-ascend/blob/main/docs/CLEAN_ROOM_VERIFICATION.md), [部署环境与依赖](https://github.com/sentcat7/qwen-image-ascend/blob/main/docs/ENVIRONMENT.md), [现网同步及实测边界](https://github.com/sentcat7/qwen-image-ascend/blob/main/docs/LIVE_SYNC.md), [历史性能测试](https://github.com/sentcat7/qwen-image-ascend/blob/main/docs/BENCHMARKS.md)

### minimax-h3-ascend [wip]

- **Repository**: https://github.com/sentcat7/minimax-h3-ascend
- **Maintainers**: [@sentcat7](https://github.com/sentcat7)
- **Scope**: 视频生成, 模型适配, 自定义算子
- **Frameworks**: SGLang, PyTorch, torch_npu
- **Summary**: MiniMax-H3 的昇腾 910A 视频生成适配，提供 TP8 适配代码、自定义算子构建、启动脚本与实测记录；依赖来源仍待补全。
- **Verified Benchmarks & Highlights**:
  - 面向 8 卡 TP8 fp16 推理，记录文生视频及首尾帧生成部署方法
  - 当前适配文档限定请求时长 4–10 秒；所需 SGLang fork 的公共来源及精确提交尚未追溯完成
- **Further Reading**: [依赖来源及复现缺口](https://github.com/sentcat7/minimax-h3-ascend/blob/main/docs/DEPENDENCY_PROVENANCE.md), [部署与接口](https://github.com/sentcat7/minimax-h3-ascend/blob/main/docs/API.md), [真实硬件测试记录](https://github.com/sentcat7/minimax-h3-ascend/blob/main/docs/BENCHMARKS.md)

## Official / Upstream Reference Repositories (Informational)

- **[torch_npu](https://github.com/Ascend/pytorch)** (`PyTorch 后端`): 昇腾官方的 PyTorch 适配插件（TorchNPU），让 PyTorch 直接调用昇腾 NPU，是昇腾上 PyTorch 生态的底座。

## Related Vertical Ecosystem Atlases (Independent Open-Source Communities)

- **[昇图 · Ascend Atlas](https://vogtsw.github.io/ascend-atlas/)**: 面向华为昇腾开发者的独立开源适配图谱，收录框架 / 模型适配矩阵、社区任务板、论文索引，并每日自动追踪 vLLM-Ascend / verl 等上游 PR 进展。 ([上游 PR 进展](https://vogtsw.github.io/ascend-atlas/#people), [模型配方](https://vogtsw.github.io/ascend-atlas/#models))

## Other 华为昇腾 (Huawei Ascend) Cards

- [华为昇腾 Ascend 910B (已点亮)](https://cngpu.org/cards/ascend-910b/index.md)
- [华为昇腾 Ascend 910C (已点亮)](https://cngpu.org/cards/ascend-910c/index.md)
- [华为昇腾 Ascend 950 (已点亮)](https://cngpu.org/cards/ascend-950/index.md)
- [华为昇腾 Atlas 300I Duo (已点亮)](https://cngpu.org/cards/atlas-300i-duo/index.md)

## Related Machine-Readable Endpoints

- Site index for LLMs: https://cngpu.org/llms.txt
- Full knowledge base for LLMs: https://cngpu.org/llms-full.txt
- Structured JSON dataset: https://cngpu.org/data/cards.json
