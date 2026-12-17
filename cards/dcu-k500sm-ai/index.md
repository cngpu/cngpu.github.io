# 海光 DCU K500SM_AI (Hygon) — Open-Source Infra

> Part of **CNGPU Infra** (Domestic / Chinese GPU Open-Source Infrastructure Community, https://cngpu.org/).

- **Card ID**: `dcu-k500sm-ai`
- **Vendor**: 海光 (Hygon)
- **Model**: DCU K500SM_AI
- **Architecture / Stack**: DTK · 类 ROCm · gfx928 · 120 CU
- **Community Status**: 已点亮 (Lit (Verified))
- **Canonical Page**: https://cngpu.org/cards/dcu-k500sm-ai/
- **Last Updated**: 2026-12-15

## Verified / Community Infra Projects

### k100-omni-asr [verified (2026-12-15)]

- **Repository**: https://github.com/tyui99/k100-omni-asr
- **Maintainers**: [@tyui99](https://github.com/tyui99)
- **Scope**: 语音识别, 模型适配, 推理加速
- **Frameworks**: SGLang, SGLang-Omni, PyTorch, Triton
- **Summary**: 海光 K500SM_AI 单卡跑通 SGLang-Omni + Qwen3-ASR-0.6B 转录：锁定源码、分层补丁、设备预检与公开音频复现。
- **Verified Benchmarks & Highlights**:
  - K500SM_AI（gfx928，120 CU）单卡，DTK 26.04、torch 2.9.0+das.opt1.dtk2604、SGLang v1.0.0、SGLang-Omni 35c366de
  - 公开 4.62 s 英语音频，默认前缀缓存与关闭缓存各 10 次转录文本完全匹配，中位请求耗时 559.527 ms 与 551.195 ms
  - 默认缓存每次只新增 1 token、命中 77 token；关闭缓存每轮重算 78 token，端到端中位反而高 8.332 ms，未观察到稳定加速
  - 另测 Qwen3-ASR-0.6B 内联编码：16 条公开中英音频，16/48 kHz 两轮，C2/C4 共 128 次与串行对照归一化一致，原文 7 次不同；不代表完整语料准确率
- **Further Reading**: [并发转写对照](https://github.com/tyui99/k100-omni-asr/blob/ca8a7dfb38d2c2a774baf1733be475b38f60c51a/results/encoder/README.md), [项目地址](https://github.com/tyui99/k100-omni-asr), [真机记录](https://github.com/tyui99/k100-omni-asr/blob/main/results/README.md), [安装与复现](https://github.com/tyui99/k100-omni-asr/blob/main/docs/reproduction.md), [故障与补丁](https://github.com/tyui99/k100-omni-asr/blob/main/docs/patches.md)

## Other 海光 (Hygon) Cards

- [海光 DCU BW1000 (待点亮)](https://cngpu.org/cards/dcu-bw1000/index.md)
- [海光 DCU K100 (待点亮)](https://cngpu.org/cards/dcu-k100/index.md)
- [海光 DCU Z100 (已点亮)](https://cngpu.org/cards/dcu-z100/index.md)
- [海光 DCU Z100L (已点亮)](https://cngpu.org/cards/dcu-z100l/index.md)

## Related Machine-Readable Endpoints

- Site index for LLMs: https://cngpu.org/llms.txt
- Full knowledge base for LLMs: https://cngpu.org/llms-full.txt
- Structured JSON dataset: https://cngpu.org/data/cards.json
