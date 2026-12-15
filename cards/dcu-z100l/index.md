# 海光 DCU Z100L (Hygon) — Open-Source Infra

> Part of **CNGPU Infra** (Domestic / Chinese GPU Open-Source Infrastructure Community, https://cngpu.org/).

- **Card ID**: `dcu-z100l`
- **Vendor**: 海光 (Hygon)
- **Model**: DCU Z100L
- **Architecture / Stack**: DTK · 类 ROCm
- **Community Status**: 已点亮 (Lit (Verified))
- **Canonical Page**: https://cngpu.org/cards/dcu-z100l/
- **Last Updated**: 2026-12-08

## Verified / Community Infra Projects

### z100-vllm [verified (2026-12-08)]

- **Repository**: https://github.com/sibadaaa/z100-vllm
- **Maintainers**: [@sibadaaa](https://github.com/sibadaaa)
- **Scope**: 推理加速, 融合算子, 投机解码, KV Cache
- **Frameworks**: vLLM, PyTorch
- **Summary**: 专为海光 DCU Z100/Z100L（gfx906）优化的 LLM 推理引擎：MTP 投机解码、FULL decode 图捕获、int8 KV 与前缀缓存。
- **Verified Benchmarks & Highlights**:
  - Qwen3.8-27B-FP8，4×gfx906，TP=4，MTP k=2；DTK 26.04 + torch 2.11.0+das + 自编 Triton 3.6
  - 7.5k 单流 ≈51–52 t/s（MTP k=2，引擎生成段）；128k ≈50 t/s（131k 实测 50.65）；131k 冷 TTFT 203 s
- **Further Reading**: [项目地址](https://github.com/sibadaaa/z100-vllm), [部署手册](https://github.com/sibadaaa/z100-vllm/blob/gfx906/main/DEPLOY.md)

## Other 海光 (Hygon) Cards

- [海光 DCU BW1000 (待点亮)](https://cngpu.org/cards/dcu-bw1000/index.md)
- [海光 DCU K100 (待点亮)](https://cngpu.org/cards/dcu-k100/index.md)
- [海光 DCU Z100 (已点亮)](https://cngpu.org/cards/dcu-z100/index.md)
- [海光 DCU K500SM_AI (已点亮)](https://cngpu.org/cards/dcu-k500sm-ai/index.md)

## Related Machine-Readable Endpoints

- Site index for LLMs: https://cngpu.org/llms.txt
- Full knowledge base for LLMs: https://cngpu.org/llms-full.txt
- Structured JSON dataset: https://cngpu.org/data/cards.json
