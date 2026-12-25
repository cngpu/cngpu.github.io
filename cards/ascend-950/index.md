# 华为昇腾 Ascend 950 (Huawei Ascend) — Open-Source Infra

> Part of **CNGPU Infra** (Domestic / Chinese GPU Open-Source Infrastructure Community, https://cngpu.org/).

- **Card ID**: `ascend-950`
- **Vendor**: 华为昇腾 (Huawei Ascend)
- **Model**: Ascend 950
- **Architecture / Stack**: CANN · 950PR / 950DT
- **Community Status**: 已点亮 (Lit (Verified))
- **Canonical Page**: https://cngpu.org/cards/ascend-950/
- **Last Updated**: 2026-12-05

## Verified / Community Infra Projects

### DeepInfer [verified (2026-12-05)]

- **Repository**: https://github.com/deepseek-ai/DeepInfer
- **Maintainers**: [@deepseek-ai](https://github.com/deepseek-ai)
- **Scope**: 推理框架, 专家并行, 确定性推理
- **Frameworks**: CANN 9.3
- **Summary**: 支撑 DeepSeek 线上服务的推理框架开源版，2026-12 起放出昇腾 950 的生产推理路径，当前支持 DeepSeek-V4.1-Flash 离线推理。
- **Verified Benchmarks & Highlights**:
  - 昇腾 950DT 专项优化：融合 attention、Mega Gate / Mega-MHC、FP8 einsum、原生 DeepSelect
  - 支持 Attention DP / CP、MoE EP + EPLB、批次不变推理与确定性采样
  - 本次开源为离线推理；KV Cache、PD 分离和 DP 负载均衡还没有开源
- **Further Reading**: [DeepEP-Ascend 通信库](https://github.com/deepseek-ai/DeepEP-Ascend)

### FlashMLA [verified (2026-12-05)]

- **Repository**: https://github.com/deepseek-ai/FlashMLA
- **Maintainers**: [@deepseek-ai](https://github.com/deepseek-ai)
- **Scope**: Attention, 稀疏注意力
- **Summary**: DeepSeek 的注意力算子库，支撑 V4.1 在 NVIDIA 与昇腾上的推理；昇腾 950 上提供稀疏 prefill / decode 和融合 norm+RoPE+attention 算子。
- **Verified Benchmarks & Highlights**:
  - 昇腾 950 稀疏 prefill 425 TFlops（98.5% 硬件峰值），decode 372 TFlops（86.1%）

### DeepGEMM-Ascend [verified (2026-12-05)]

- **Repository**: https://github.com/deepseek-ai/DeepGEMM-Ascend
- **Maintainers**: [@deepseek-ai](https://github.com/deepseek-ai)
- **Scope**: GEMM, MoE
- **Summary**: DeepGEMM 的昇腾版，API 与包名完全兼容，支持 BF16 / FP8 / FP4 GEMM、MQA logits 和 MegaMoE。

### TileKernels [verified (2026-12-05)]

- **Repository**: https://github.com/deepseek-ai/TileKernels
- **Maintainers**: [@deepseek-ai](https://github.com/deepseek-ai)
- **Scope**: 融合算子
- **Frameworks**: TileLang
- **Summary**: DeepSeek 用 TileLang 写的算子库，2026-09 起带昇腾后端，运行时自动选择，需要 Ascend 950 + CANN 9.3。

### DeepSelect [verified (2026-12-05)]

- **Repository**: https://github.com/deepseek-ai/DeepSelect
- **Maintainers**: [@deepseek-ai](https://github.com/deepseek-ai)
- **Scope**: TopK, 采样
- **Summary**: DeepSeek 稀疏注意力（DSA）与采样器用的高性能 TopK 算子，同时支持 CUDA 和昇腾。

### vllm-ascend [verified (2026-12-05)]

- **Repository**: https://github.com/vllm-project/vllm-ascend
- **Maintainers**: [@vllm-project](https://github.com/vllm-project)
- **Scope**: 推理服务
- **Frameworks**: vLLM
- **Summary**: vLLM 社区维护的昇腾硬件插件，也是 vLLM 官方推荐的昇腾接入方式，装上插件后用 vLLM 的标准接口部署。
- **Verified Benchmarks & Highlights**:
  - 支持 Atlas 800I A2 / A3、Atlas 300I Duo、Ascend 950PR / 950DT
  - 2026-10 发布 v0.30.0 正式版

### triton-ascend [verified (2026-12-05)]

- **Repository**: https://github.com/triton-lang/triton-ascend
- **Maintainers**: [@triton-lang](https://github.com/triton-lang)
- **Scope**: 内核 DSL
- **Frameworks**: Triton
- **Summary**: Triton 语言与编译器的昇腾后端，vLLM、SGLang、FlagGems 里的关键 Triton 算子已完成适配。
- **Verified Benchmarks & Highlights**:
  - 支持 Atlas A2 / A3 与 Ascend 950PR / 950DT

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

- [华为昇腾 Ascend 910B (已点亮)](https://cngpu.org/cards/ascend-910b/index.md)
- [华为昇腾 Ascend 910C (已点亮)](https://cngpu.org/cards/ascend-910c/index.md)
- [华为昇腾 Atlas 300I Duo (已点亮)](https://cngpu.org/cards/atlas-300i-duo/index.md)
- [华为昇腾 Ascend 910A (已点亮)](https://cngpu.org/cards/ascend-910a/index.md)

## Related Machine-Readable Endpoints

- Site index for LLMs: https://cngpu.org/llms.txt
- Full knowledge base for LLMs: https://cngpu.org/llms-full.txt
- Structured JSON dataset: https://cngpu.org/data/cards.json
