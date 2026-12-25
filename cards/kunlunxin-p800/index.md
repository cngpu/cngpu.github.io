# 昆仑芯 P800 (Kunlunxin) — Open-Source Infra

> Part of **CNGPU Infra** (Domestic / Chinese GPU Open-Source Infrastructure Community, https://cngpu.org/).

- **Card ID**: `kunlunxin-p800`
- **Vendor**: 昆仑芯 (Kunlunxin)
- **Model**: P800
- **Architecture / Stack**: XPU-P
- **Community Status**: 已点亮 (Lit (Verified))
- **Canonical Page**: https://cngpu.org/cards/kunlunxin-p800/
- **Last Updated**: 2026-12-21

## Verified / Community Infra Projects

### vllm-p800 [verified (2026-12-21)]

- **Repository**: https://github.com/Kingtous/vllm-p800
- **Maintainers**: [@Kingtous](https://github.com/Kingtous)
- **Scope**: 推理部署, 安装器, 运行环境配置, 依赖解析
- **Frameworks**: vLLM, PyTorch
- **Summary**: 昆仑芯 P800 的 vLLM 运行栈安装包：pip 安装后自动部署厂商闭源组件、vLLM 0.25.1 与 vLLM-Kunlun 插件。需 Python 3.10、root 权限与 XPU 驱动。
- **Verified Benchmarks & Highlights**:
  - Python 3.10 / torch 2.9.0 / vLLM 0.25.1 / vLLM-Kunlun v0.25.1-dev；xpytorch cp310-torch290、kunlun_ops 0.1.227、xspeedgate_ops 1.5.1
  - 运行前提：Linux x86_64、Python 3.10（厂商 wheel 仅 cp310）、root 权限（xpytorch 安装调用 dpkg 并链接系统库目录）、昆仑 XPU 设备与驱动、可访问 PyPI / GitHub / 厂商 BOS 站点
  - Qwen3-8B fp16 单卡 TP=1，输入 1024 / 输出 256：单流 92.4 tok/s、TTFT p50 0.072 s；16 并发 1214.7 tok/s；64 并发 3173.4 tok/s
  - Qwen3-8B fp16 输入 4096 / 输出 128：单流 77.1 tok/s、TTFT p50 0.208 s；16 并发 911.4 tok/s
  - 同一场景对照（输入 1024 / 输出 256、16 并发、每档 16 个请求、unique prompts）：fp16 相对 bf16 约 2.8×（955.1 vs 345.9 tok/s），block size 由 16 调至 128 约 1.26×（1203.8 vs 955.1 tok/s），关闭 CUDA Graph 约 0.48×（460.1 vs 955.1 tok/s）
  - 输入 4096 / 输出 128、48 请求：gpu-memory-utilization 由 0.4 调至 0.85 后，48 并发吞吐由 368.5 tok/s 升至 1534.9 tok/s（KV 由 132k 增至 447k tokens）
  - 缓存条件：bench 的 prompt 在并发循环之前一次性生成，各并发档复用同一批输入，跨档位存在 prefix cache 命中；上游「不享受 prefix cache 命中」的表述仅对单档内成立
  - 复现须显式统一端口：serve 未指定 --port 时 vLLM 默认监听 8000，bench 默认请求 8356，参考数据采集于 8360–8372
- **Further Reading**: [项目地址](https://github.com/Kingtous/vllm-p800), [性能数据](https://github.com/Kingtous/vllm-p800/tree/main/benchmarks)

## Other 昆仑芯 (Kunlunxin) Cards

- [昆仑芯 R200 (待点亮)](https://cngpu.org/cards/kunlunxin-r200/index.md)

## Related Machine-Readable Endpoints

- Site index for LLMs: https://cngpu.org/llms.txt
- Full knowledge base for LLMs: https://cngpu.org/llms-full.txt
- Structured JSON dataset: https://cngpu.org/data/cards.json
