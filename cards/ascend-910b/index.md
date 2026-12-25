# 华为昇腾 Ascend 910B (Huawei Ascend) — Open-Source Infra

> Part of **CNGPU Infra** (Domestic / Chinese GPU Open-Source Infrastructure Community, https://cngpu.org/).

- **Card ID**: `ascend-910b`
- **Vendor**: 华为昇腾 (Huawei Ascend)
- **Model**: Ascend 910B
- **Architecture / Stack**: CANN · Atlas A2
- **Community Status**: 已点亮 (Lit (Verified))
- **Canonical Page**: https://cngpu.org/cards/ascend-910b/
- **Last Updated**: 2026-12-05

## Verified / Community Infra Projects

### vllm-ascend [verified (2026-12-05)]

- **Repository**: https://github.com/vllm-project/vllm-ascend
- **Maintainers**: [@vllm-project](https://github.com/vllm-project)
- **Scope**: 推理服务
- **Frameworks**: vLLM
- **Summary**: vLLM 社区维护的昇腾硬件插件，也是 vLLM 官方推荐的昇腾接入方式，装上插件后用 vLLM 的标准接口部署。
- **Verified Benchmarks & Highlights**:
  - 支持 Atlas 800I A2 / A3、Atlas 300I Duo、Ascend 950PR / 950DT
  - 2026-10 发布 v0.30.0 正式版；A2 为主力适配平台

### triton-ascend [verified (2026-12-05)]

- **Repository**: https://github.com/triton-lang/triton-ascend
- **Maintainers**: [@triton-lang](https://github.com/triton-lang)
- **Scope**: 内核 DSL
- **Frameworks**: Triton
- **Summary**: Triton 语言与编译器的昇腾后端，vLLM、SGLang、FlagGems 里的关键 Triton 算子已完成适配。
- **Verified Benchmarks & Highlights**:
  - 支持 Atlas A2 / A3 与 Ascend 950PR / 950DT

### tilelang-ascend [verified (2026-12-05)]

- **Repository**: https://github.com/tile-ai/tilelang-ascend
- **Maintainers**: [@tile-ai](https://github.com/tile-ai)
- **Scope**: 内核 DSL, Attention
- **Frameworks**: TileLang
- **Summary**: TileLang 的昇腾专用版本，用 Python 写高性能昇腾内核，自带 Flash Attention / Sparse Flash Attention 示例。
- **Verified Benchmarks & Highlights**:
  - 在 A2 / A3 上测试验证
  - pip 安装 wheel 即可使用

### LMCache-Ascend [verified (2026-12-05)]

- **Repository**: https://github.com/LMCache/LMCache-Ascend
- **Maintainers**: [@LMCache](https://github.com/LMCache)
- **Scope**: KV Cache
- **Frameworks**: LMCache, vLLM
- **Summary**: LMCache 的昇腾插件，在昇腾上做 KV Cache 卸载与复用，配合 vLLM 使用。
- **Verified Benchmarks & Highlights**:
  - 支持 Atlas A2 / A3 与 Ascend 950PR / 950DT

## Official / Upstream Reference Repositories (Informational)

- **[torch_npu](https://github.com/Ascend/pytorch)** (`PyTorch 后端`): 昇腾官方的 PyTorch 适配插件（TorchNPU），让 PyTorch 直接调用昇腾 NPU，是昇腾上 PyTorch 生态的底座。

## Related Vertical Ecosystem Atlases (Independent Open-Source Communities)

- **[昇图 · Ascend Atlas](https://vogtsw.github.io/ascend-atlas/)**: 面向华为昇腾开发者的独立开源适配图谱，收录框架 / 模型适配矩阵、社区任务板、论文索引，并每日自动追踪 vLLM-Ascend / verl 等上游 PR 进展。 ([上游 PR 进展](https://vogtsw.github.io/ascend-atlas/#people), [模型配方](https://vogtsw.github.io/ascend-atlas/#models))

## Other 华为昇腾 (Huawei Ascend) Cards

- [华为昇腾 Ascend 910C (已点亮)](https://cngpu.org/cards/ascend-910c/index.md)
- [华为昇腾 Ascend 950 (已点亮)](https://cngpu.org/cards/ascend-950/index.md)
- [华为昇腾 Atlas 300I Duo (已点亮)](https://cngpu.org/cards/atlas-300i-duo/index.md)
- [华为昇腾 Ascend 910A (已点亮)](https://cngpu.org/cards/ascend-910a/index.md)

## Related Machine-Readable Endpoints

- Site index for LLMs: https://cngpu.org/llms.txt
- Full knowledge base for LLMs: https://cngpu.org/llms-full.txt
- Structured JSON dataset: https://cngpu.org/data/cards.json
