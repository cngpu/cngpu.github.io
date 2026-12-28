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

### hygon-k500-infra [verified (2026-12-15)]

- **Repository**: https://github.com/tyui99/hygon-k500-infra
- **Maintainers**: [@tyui99](https://github.com/tyui99)
- **Scope**: 语音识别, 模型适配, 推理加速, 训练诊断
- **Frameworks**: SGLang, SGLang-Omni, PyTorch, Triton
- **Summary**: 海光 K500SM_AI 训推基础设施：Qwen3-ASR 部署、SeedTTS 配对评测、算子与通信诊断、真实模型全参数双卡训练。
- **Verified Benchmarks & Highlights**:
  - K500SM_AI（gfx928，120 CU）单卡，DTK 26.04、torch 2.9.0+das.opt1.dtk2604、SGLang v1.0.0、SGLang-Omni 35c366de
  - 公开 4.62 s 英语音频，默认前缀缓存与关闭缓存各 10 次转录文本完全匹配，中位请求耗时 559.527 ms 与 551.195 ms
  - 默认缓存每次只新增 1 token、命中 77 token；关闭缓存每轮重算 78 token，端到端中位反而高 8.332 ms，未观察到稳定加速
  - 另测 Qwen3-ASR-0.6B 内联编码：16 条公开中英音频，16/48 kHz 两轮，C2/C4 共 128 次与串行对照归一化一致，原文 7 次不同；不代表完整语料准确率
  - Qwen3-ASR-1.7B，海光适配服务，SeedTTS warm、并发 32：英文 1088/1088 评分（666 个不同音频），语料 WER 1.2107%；中文 2020/2020 评分（1010 个不同音频），语料 CER 0.6173%。无失败或漏评，重复音频按请求计入。同配置英文复测 1088 对中 2 对归一化转写不同
  - WER/CER 采用固定 Omni 官方评分器，汇总归一化词/字符的替换、删除、插入数并除以参考词/字符总数；逐样本转写变化衡量复测一致性
  - Qwen3-ASR-0.6B-hf 全参训练（7.82 亿参数），两张 K500、BF16 autocast / FP32 参数、全局 batch8、固定 microbatch4：配对复测单卡/双卡 1459.11/991.48 ms，跨拓扑训练损失在记录精度内相同，最终验证损失相对差最高 1.65%。另组双卡只替换 AdamW，整步 998.89→905.87 ms。公开小样本系统诊断
- **Further Reading**: [1.7B 评测与配对复现](https://github.com/tyui99/hygon-k500-infra/blob/81a4f805ea60217a125cda48d6c0ad5d774e52e1/experiments/qkv/paired.md), [并发转写对照](https://github.com/tyui99/hygon-k500-infra/blob/ca8a7dfb38d2c2a774baf1733be475b38f60c51a/results/encoder/README.md), [项目地址](https://github.com/tyui99/hygon-k500-infra), [真机记录](https://github.com/tyui99/hygon-k500-infra/blob/main/results/README.md), [安装与复现](https://github.com/tyui99/hygon-k500-infra/blob/main/docs/reproduction.md), [故障与补丁](https://github.com/tyui99/hygon-k500-infra/blob/main/docs/patches.md), [真实 ASR 全参数双卡训练](https://github.com/tyui99/hygon-k500-infra/blob/add1d0bfa459b656f2444d94424285ecea20be6c/experiments/asr_ddp/README.md)

## Other 海光 (Hygon) Cards

- [海光 DCU BW1000 (待点亮)](https://cngpu.org/cards/dcu-bw1000/index.md)
- [海光 DCU K100 (待点亮)](https://cngpu.org/cards/dcu-k100/index.md)
- [海光 DCU Z100 (已点亮)](https://cngpu.org/cards/dcu-z100/index.md)
- [海光 DCU Z100L (已点亮)](https://cngpu.org/cards/dcu-z100l/index.md)

## Related Machine-Readable Endpoints

- Site index for LLMs: https://cngpu.org/llms.txt
- Full knowledge base for LLMs: https://cngpu.org/llms-full.txt
- Structured JSON dataset: https://cngpu.org/data/cards.json
