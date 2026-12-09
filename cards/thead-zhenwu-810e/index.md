# 平头哥 真武 810E (T-Head) — Open-Source Infra

> Part of **CNGPU Infra** (Domestic / Chinese GPU Open-Source Infrastructure Community, https://cngpu.org/).

- **Card ID**: `thead-zhenwu-810e`
- **Vendor**: 平头哥 (T-Head)
- **Model**: 真武 810E
- **Architecture / Stack**: SAIL · ppu_10 · 98 GB
- **Community Status**: 已点亮 (Lit (Verified))
- **Canonical Page**: https://cngpu.org/cards/thead-zhenwu-810e/
- **Last Updated**: 2026-12-08

## Verified / Community Infra Projects

### zw810e-infra [verified (2026-12-08)]

- **Repository**: https://github.com/cngpu/zw810e-infra
- **Maintainers**: [@spyzss](https://github.com/spyzss)
- **Scope**: KV Cache, 训练算子, 量化, 通信, Multi-LoRA, 诊断工具, 视频推理
- **Frameworks**: LMCache, VeOmni, Wan2.2, vLLM, Mooncake, PyTorch
- **Summary**: 面向真武 810E（ppu_10）补齐官方生态之外的七大能力：LMCache KV 卸载、VeOmni/Wan2.2 多模态训练核、W4A16/确定性、Mooncake TENT Barex、Multi-LoRA、profile/audit 与 DiT W8A8 INT8 推理。
- **Verified Benchmarks & Highlights**:
  - LMCache 32 层 Paged KV 卸载达 24.2–26.1 GB/s（8 KB 快 20.2×–20.6×），Mode C 16K–64K 异步预取重叠 95.8%–96.8%
  - VeOmni / WAM / VLA 原生 fwd+bwd 核加速 2.31×–7.96×，真实 5.0B Wan2.2-TI2V-5B 训练 1.18×–1.22× 且峰值显存省 8.51 GiB (-26.55%)
  - ppu_int8_dit（HGCC + NVCC 双编译）释放 810E 260.7 TOPs INT8 算力，真实 5.0B Wan2.2-TI2V-5B 推理加速 1.74×、峰值显存省 47.5%（cos=0.9990–0.9993）
  - Mooncake 上游 barex_port 修复 + 新一代 TENT BarexTransport（172/172 上游 C++ 单测 + tebench），PAI-DLC 2 节点 vsolar_0 128 MiB 跨机 Write 28.30 GB/s / Read 24.34 GB/s
  - 810E W4A16 decode 1.79×–2.64×、batch_invariant_mode() 漂移清零 0.0、ppu-punica vLLM QKV decode 1.63×–1.69×；ppu-opt 诊断工具及全仓 761/761 实机通过
- **Further Reading**: [技术长文](https://ravenembodied-blog.chengpy23.workers.dev/posts/dissecting-zhenwu-810e)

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

- **[pytorch-for-sail](https://github.com/t-head/pytorch-for-sail)** (`PyTorch 后端`): 真武 PPU 版 PyTorch。设备接口仍放在 torch.cuda 命名空间下，用 Sailify 转换设备代码再由 hgcc 编译。
- **[sglang-for-sail](https://github.com/t-head/sglang-for-sail)** (`推理服务`): SGLang 的真武 PPU 分支，带 PPU 专用算子和调好参数的 MoE 路径。
- **[triton-for-sail](https://github.com/t-head/triton-for-sail)** (`内核 DSL`): Triton 语言与编译器的 PPU 后端，tl.dot 编译到 PPU 的 MMA 指令，支持 FP16 / FP8。
- **[tilelang-for-sail](https://github.com/t-head/tilelang-for-sail)** (`内核 DSL`): TileLang 的 PPU 版本，用 Python 写高性能 PPU 内核。
- **[sailify](https://github.com/t-head/sailify)** (`CUDA 兼容`): 把 CUDA 源码自动翻译成 PPU 的 HGGC 代码，一条命令转换整个项目，是 SAIL 做 CUDA 兼容的关键工具。
- **[actlize](https://github.com/t-head/actlize)** (`算子模板, GEMM`): NVIDIA CUTLASS 3.6.0 的 PPU 重制版，覆盖 810E 与 M890 两种架构，支持 FP16 / BF16 / TF32 / INT8 张量运算。
- **[DeepGEMM-for-sail](https://github.com/t-head/DeepGEMM-for-sail)** (`GEMM`): DeepSeek DeepGEMM 的 PPU 移植版，矩阵乘算子库。
- **[FlashMLA-for-sail](https://github.com/t-head/FlashMLA-for-sail)** (`Attention`): DeepSeek FlashMLA 的 PPU 移植版，多头潜在注意力算子。
- **[flash-attention-for-sail](https://github.com/t-head/flash-attention-for-sail)** (`Attention`): FlashAttention 的 PPU 移植版。
- **[pccl](https://github.com/t-head/pccl)** (`集合通信`): PPU 集合通信库（对应 NCCL），支持 PCIe、ICNLink、ICNSwitch 互联和 RDMA / TCP 网络。
- **[MoonEP-for-sail](https://github.com/t-head/MoonEP-for-sail)** (`专家并行`): MoonEP 的 PPU 版：用动态冗余专家把 MoE 各 rank 的 token 负载做到完全均衡，集成 PCCL。
- **[QLean-for-SAIL](https://github.com/t-head/QLean-for-SAIL)** (`量化`): 模型权重量化与格式转换工具，BF16 / FP8 / MXFP4 / INT4 可互转，目标格式含 INT8 W8A8、FP8 和 MXFP4。
- **[sailbandwidth](https://github.com/t-head/sailbandwidth)** (`诊断工具`): 真武 PPU 的带宽测量工具。
- **[hggc-samples](https://github.com/t-head/hggc-samples)** (`上手示例`): PPU 的 HGGC 编程示例，上手写自定义算子从这里开始。
- **[Mooncake (USE_BAREX)](https://github.com/kvcache-ai/Mooncake)** (`KV Cache, PD 分离`): 上游已合入 accl-barex 传输后端（#1045），阿里云文档与 flitai-io/gpuworks 均已公开 810E Mooncake + BAREX PD 分离方案。
- **[ROLL](https://github.com/alibaba/ROLL)** (`RL`): 阿里开源 RL 框架，已合入 PPU HGGC 运行时与 SDK 2.2.0 适配（#172/#489/#518）；另有 flytiger-eco 公开 verl/slime/Miles 的 SAIL 适配。

## Other 平头哥 (T-Head) Cards

- [平头哥 真武 M890 (已点亮)](https://cngpu.org/cards/thead-zhenwu-m890/index.md)
- [平头哥 含光 800 (待点亮)](https://cngpu.org/cards/thead-hanguang800/index.md)

## Related Machine-Readable Endpoints

- Site index for LLMs: https://cngpu.org/llms.txt
- Full knowledge base for LLMs: https://cngpu.org/llms-full.txt
- Structured JSON dataset: https://cngpu.org/data/cards.json
