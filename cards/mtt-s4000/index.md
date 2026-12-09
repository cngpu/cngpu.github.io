# 摩尔线程 MTT S4000 (Moore Threads) — Open-Source Infra

> Part of **CNGPU Infra** (Domestic / Chinese GPU Open-Source Infrastructure Community, https://cngpu.org/).

- **Card ID**: `mtt-s4000`
- **Vendor**: 摩尔线程 (Moore Threads)
- **Model**: MTT S4000
- **Architecture / Stack**: MUSA · mp_22 · 48 GB
- **Community Status**: 已点亮 (Lit (Verified))
- **Canonical Page**: https://cngpu.org/cards/mtt-s4000/
- **Last Updated**: 2026-12-06

## Verified / Community Infra Projects

### s4000-infra [verified (2026-12-06)]

- **Repository**: https://github.com/lx6800/s4000-infra
- **Maintainers**: [@lx6800](https://github.com/lx6800)
- **Scope**: 推理加速, 微基准画像, 集合通信, 融合算子, KV Cache, RL, 训练算子, 诊断工具
- **Frameworks**: vLLM, PyTorch, MCCL
- **Summary**: 8×MTT S4000（mp_22）大模型推理与系统全栈 infra：含微架构画像、vLLM 36.2× 修复、5.46× 自研 P2P AllReduce、6 套原生融合算子、PCIe Gen5 KV 卸载、VMM 休眠、IPC 防护与诊断 CLI。
- **Verified Benchmarks & Highlights**:
  - 真机 vLLM-MUSA：修复 block_size=16 陷阱恢复 36.2×（11.1→401.9 tok/s）；36 层 Qwen3-8B BF16 TP=4 达 1,148.3 out / 2,763.0 total tok/s（+84.3% vs TP=1）；Qwen3-1.7B TP=8 达 2,252.9 out / 5,420.9 total tok/s
  - 自研 mp_22 P2P AllReduce（max_err=0）碾压 MCCL：2 卡 5.46×（38.0 GB/s）、4 卡 MPB 4.65×（23.5 µs / 24.7 GB/s）、8 卡 3.83×（38.8 µs / 8.5 GB/s）
  - mp_22 硬件画像：24 MB L2（780.5 GB/s）、GDDR6 699.9 GB/s（91.1%）、BF16 77.35 TFLOPS、3.96× 启动悬崖；证实 PCIe DMA 重叠 99.4%–100% 而 MCCL+计算仅 0.5%–3.6%
  - 6 套 -fno-fast-math 原生 mp_22 融合核：零除法 3D Vision RoPE 5.28×、SwiGLU-Bwd 4.58×、Add+RMSNorm+INT8 4.52×、Add+RMSNorm 3.06×（残差逐比特一致）、掩码安全 TopK-Softmax 1.60×
  - PCIe Gen5 KV 卸载引擎 musa_kvcacheio：16K 前缀召回较 vLLM 冷预填充 TTFT 加速 65.52×（2,856.7→43.6 ms），48 层 64K 提速 21.3×（41.5 GB/s），5 卡全双工 100/100 零字节差异
  - 原生 MUSA VMM sleep_mode：单卡 16 GiB 7.41 ms 休眠释放 15.90 GiB、28.99 ms 唤醒异步清零、0 计算图重捕获
  - 真机复现并修复 MUSA 5.2 IPC 子切片丢失偏移陷阱（muMemGetAddressRange_v2 零字节差异），并沉淀 10 条实测排障手册与一键 11 阶段 verify_all.sh
- **Further Reading**: [技术长文：解剖摩尔线程 MTT S4000](https://github.com/lx6800/s4000-infra/blob/main/docs/DISSECTING_MTT_S4000.md), [8×S4000 排障与架构边界手册](https://github.com/lx6800/s4000-infra/blob/main/docs/TROUBLESHOOTING.md)

## Official / Upstream Reference Repositories (Informational)

- **[torch_musa](https://github.com/MooreThreads/torch_musa)** (`PyTorch 后端`): PyTorch 的 MUSA 后端，摩尔线程 GPU 上几乎所有上层框架都建在它之上。
- **[torchada](https://github.com/MooreThreads/torchada)** (`CUDA 兼容`): torch_musa 的 CUDA 兼容层：import 一次，torch.cuda.* 代码不用改就能跑在摩尔线程 GPU 上。
- **[vllm-musa](https://github.com/MooreThreads/vllm-musa)** (`推理服务`): vLLM 的官方 MUSA 版本，附新模型镜像和部署配方。
- **[mutlass](https://github.com/MooreThreads/mutlass)** (`算子模板`): MUSA 版 CUTLASS：线性代数模板库，写自定义 GEMM 类算子的基础。
- **[tilelang_musa](https://github.com/MooreThreads/tilelang_musa)** (`内核 DSL`): TileLang 的 MUSA 深度适配版，改了编译流水线以面向 MUSA 工具链，用来写高性能内核。
- **[MT-DeepEP](https://github.com/MooreThreads/MT-DeepEP)** (`专家并行`): DeepEP 的 MUSA 版本：MoE 专家并行的高效通信库。
- **[mccl](https://github.com/MooreThreads/mccl)** (`集合通信`): MUSA 多卡集合通信库（对应 NCCL）：all-reduce、all-gather、reduce-scatter 等。

## Other 摩尔线程 (Moore Threads) Cards

- [摩尔线程 MTT S5000 (已点亮)](https://cngpu.org/cards/mtt-s5000/index.md)
- [摩尔线程 MTT S80 (待点亮)](https://cngpu.org/cards/mtt-s80/index.md)

## Related Machine-Readable Endpoints

- Site index for LLMs: https://cngpu.org/llms.txt
- Full knowledge base for LLMs: https://cngpu.org/llms-full.txt
- Structured JSON dataset: https://cngpu.org/data/cards.json
