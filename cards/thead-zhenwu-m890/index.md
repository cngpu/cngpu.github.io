# 平头哥 真武 M890 (T-Head) — Open-Source Infra

> Part of **CNGPU Infra** (Domestic / Chinese GPU Open-Source Infrastructure Community, https://cngpu.org/).

- **Card ID**: `thead-zhenwu-m890`
- **Vendor**: 平头哥 (T-Head)
- **Model**: 真武 M890
- **Architecture / Stack**: SAIL · ppu_15
- **Community Status**: 已点亮 (Lit (Verified))
- **Canonical Page**: https://cngpu.org/cards/thead-zhenwu-m890/
- **Last Updated**: 2026-12-06

## Verified / Community Infra Projects

### vllm-sail [verified (2026-12-06)]

- **Repository**: https://github.com/vllm-project/vllm-sail
- **Maintainers**: [@vllm-project](https://github.com/vllm-project)
- **Scope**: 推理服务, 量化
- **Frameworks**: vLLM
- **Summary**: vLLM 社区维护的真武 PPU 硬件插件，已收进 vLLM 官方组织，装上即可用 vLLM 标准接口部署。
- **Verified Benchmarks & Highlights**:
  - 支持真武 810E（ppu_10）与 M890（ppu_15）
  - 稀疏 FlashMLA，含 FP8 稠密 decode 与可选的 fused norm-rope
  - 加载时在线量化：fp8-to-int8、bf16-to-int8、fp8-to-bf16
  - 覆盖 BF16/FP16、INT8、FP8、MXFP8 模拟、MXFP4 与部分 INT4 路径

## Official / Upstream Reference Repositories (Informational)

- **[actlize](https://github.com/t-head/actlize)** (`算子模板, GEMM`): CUTLASS 3.6.0 的 PPU 重制版，M890（ppu_15）与 810E 共用这套 GEMM 模板。
- **[pytorch-for-sail](https://github.com/t-head/pytorch-for-sail)** (`PyTorch 后端`): 真武 PPU 版 PyTorch，与 810E 共用同一套 SAIL 软件栈。
- **[sail-train-recipes (verl / slime)](https://github.com/flytiger-eco/sail-train-recipes)** (`RL, 训练`): FlyTiger 生态公开的 8× M890 共置 Megatron 训练 + SGLang rollout GRPO 配方（verl #29 / slime #22）。
- **[miles-for-sail](https://github.com/flytiger-eco/miles-for-sail)** (`RL`): Miles 强化学习框架的真武 SAIL 适配分支与上游 PR #4992。
- **[ROLL](https://github.com/alibaba/ROLL)** (`RL`): 阿里开源 RL 框架，支持真武 PPU HGGC 运行时与 SDK 2.2.0 适配。
- **[Mooncake (USE_BAREX)](https://github.com/kvcache-ai/Mooncake)** (`KV Cache, PD 分离`): 上游已合入 accl-barex 传输后端（#1045），配合 vllm-sail / sglang-for-sail 支撑跨节点 PD 分离。
- **[gpuworks (PPU PD)](https://github.com/flitai-io/gpuworks)** (`PD 分离, 推理服务`): 开源多卡/跨节点 PD 分离部署配方，包含 vLLM/SGLang 在 PPU 上的 Mooncake RoCE 与同机 IPC 集成。

## Other 平头哥 (T-Head) Cards

- [平头哥 真武 810E (已点亮)](https://cngpu.org/cards/thead-zhenwu-810e/index.md)
- [平头哥 含光 800 (待点亮)](https://cngpu.org/cards/thead-hanguang800/index.md)

## Related Machine-Readable Endpoints

- Site index for LLMs: https://cngpu.org/llms.txt
- Full knowledge base for LLMs: https://cngpu.org/llms-full.txt
- Structured JSON dataset: https://cngpu.org/data/cards.json
