# 摩尔线程 MTT S5000 (Moore Threads) — Open-Source Infra

> Part of **CNGPU Infra** (Domestic / Chinese GPU Open-Source Infrastructure Community, https://cngpu.org/).

- **Card ID**: `mtt-s5000`
- **Vendor**: 摩尔线程 (Moore Threads)
- **Model**: MTT S5000
- **Architecture / Stack**: MUSA · mp_31 · 80 GB
- **Community Status**: 已点亮 (Lit (Verified))
- **Canonical Page**: https://cngpu.org/cards/mtt-s5000/
- **Last Updated**: 2026-12-30

## Verified / Community Infra Projects

### s5000-infra [verified (2026-12-06)]

- **Repository**: https://github.com/cngpu/s5000-infra
- **Maintainers**: [@spyzss](https://github.com/spyzss), [@JoeyXuquant11](https://github.com/JoeyXuquant11)
- **Scope**: 推理加速, 融合算子, KV Cache, 专家并行, RL, 训练算子, 诊断工具, GEMM, FlashAttention, 稀疏注意力
- **Frameworks**: vLLM, SGLang, Mooncake, MT-DeepEP, VeOmni, PyTorch (torch_musa), MATE
- **Summary**: MTT S5000 的大模型推理 / RL / 训练全栈 infra：涵盖 vLLM/SGLang 推理加速、KV/IPC/VMM、纯 C++/LLVM IR BF16 与 Blockwise FP8 GEMM、FA256 反向及块稀疏注意力算子。
- **Verified Benchmarks & Highlights**:
  - 8 卡 Qwen3-30B-A3B-FP8：BS=64 达 2,750.2 out tok/s，BS=128 达 3,184.5 out / 19,284 total tok/s，消除 ~1,900 图上限抖动
  - MoE 激活 + FP8 量化融合 28.1×，全系 BF16 FP8 Post-Grad DeepGEMM 融合 1.77×–2.27×
  - KV Cache 卸载 46.8–52.2 GB/s；16K–64K 异步预取 6.53×–23.20×，真机 OffloadingConnector 稳态 3.0×
  - SGLang HiCache 修复 + Mooncake MUSA 5.2 IPC 适配
  - MUSA VMM sleep mode：释放 ~98 GiB，亚秒级唤醒，零计算图重录
  - s5000-opt doctor / profile 一键体检与慢算子定位
  - 纯 C++/LLVM IR GEMM（零 muBLAS/mubin，全核 0B spill）：BF16 GEMM 25 标准 shape 达官方汇编 97.99%（17 极端 shape 104.18%）；Blockwise FP8 Mode A 715–733 TF，Mode B Wgrad 达官方 .mubin 119.2%–124.6%
  - 纯 MUSA C++ 注意力算子：head_dim=256 FA 反向达 289.1 TF（较 mate +74.9%，含逐比特确定性双核）；Block-Sparse Attention (128,64) 融合反向达 330.7 TF（零 TileLang/MATE 依赖）
- **Further Reading**: [技术长文](https://ravenembodied-blog.chengpy23.workers.dev/posts/dissecting-mtt-s5000)

### s5000-sim-lab [verified (2026-12-07)]

- **Repository**: https://github.com/cngpu/s5000-sim-lab
- **Maintainers**: [@spyzss](https://github.com/spyzss)
- **Scope**: 具身仿真, GPU 物理, 强化学习, 批量视觉, 多卡通信, 3D 可视化
- **Frameworks**: Warp, MuJoCo Warp, MjLab, RSL-RL, Viser, Blender Cycles
- **Summary**: MTT S5000 开源 GPU 机器人仿真与具身强化学习全栈（warp-musa → mujoco_warp → mjlab）：零 EGL 批量视觉、8 卡 MCCL RL、预构建 wheel 与无头 3D 可视化。
- **Verified Benchmarks & Highlights**:
  - 原生 warp-musa + 零修改 mujoco_warp 3.10：刚体冷缓存误差 5.15e-9（Cartpole）至 6.66e-6（16× G1）；补丁 0006 根治未修改 YAM ccd_kernel Error 700（冷编译 15.1×）并打通软体 collision_flex（1.65e-6）
  - 原生 mp_31 零 Spill 转置 SMEM-BVH2 视觉（priv=0 B，受 cycles_musa 启发）：Unitree G1 35 网格 64×64 达 118,896 FPS（较初版 Warp 25.6×）、Cartpole 786,502 FPS、LiDAR 1.06M scans/s，零拷贝同流竞争差 0.0
  - 可选 cycles_musa 照片级 PBR Replicator 桥接：Unitree G1 GPU vs CPU PSNR 77.78 dB、IndexOB 99.9996%、深度 1.0 μm，单卡 N=4 并发 2.645 FPS（仅占 5.83% 显存）
  - 8 卡 MTT S5000 MCCL 分布式 PPO：4,096 并行 Unitree G1 达 8,377.5 env / 33,510 phys FPS（92.3% 扩展效率），Cartpole 达 44,031 env / 220,154 phys FPS
  - 关闭 Warp MUSA Mempool（enable_mempools_at_init=False）根治长训内存增长，并使 4 卡 Unitree G1 吞吐再提 +39.5% 至 5,955.4 env FPS
  - 四形态真实 RL 训练闭环：Unitree Go1 2 卡前向小跑 vx=+0.77 m/s（0 跌倒）、Cartpole Swingup 127.5×、YAM 机械臂 2.01×、G1 4 卡 250/250 零跌倒站立
  - 提供 8.96 MiB 零编译预构建 warp-musa wheel 与无头远程浏览器 Viser 3D 查看器，一键隔离 venv 上手
- **Further Reading**: [技术长文](https://ravenembodied-blog.chengpy23.workers.dev/posts/gpu-robotics-sim-mtt-s5000)

### cycles_musa [verified (2026-12-08)]

- **Repository**: https://github.com/Hsch22/cycles_musa
- **Maintainers**: [@Hsch22](https://github.com/Hsch22)
- **Scope**: 仿真渲染, 光线追踪, CUDA 兼容, 融合算子, 编译器适配, 多进程并发
- **Frameworks**: Blender 4.5.3 LTS, Blender 5.1.x, Cycles
- **Summary**: MTT S5000（mp_31，80 GiB，MUSA 5.2.0）零修改运行官方 Blender 4.5.3 LTS / 5.1.x Cycles GPU Wavefront 路径追踪渲染栈：含非侵入 MUSA 核构建、libcuda 驱动垫片、零 spill SMEM BVH 栈与 12 项 mcc 5.2 修复。
- **Verified Benchmarks & Highlights**:
  - 非侵入零补丁部署：官方 blender-4.5.3 / 5.1.2 二进制原样运行，通过 libcuda.so.1 垫片（-Werror 真机编译校验）与 8.2 MB 统一 .mubin 接管，支持三档构建、ELF ABI 审计与 GitHub Actions CI
  - 1× MTT S5000 端到端核函数提速 5.85×：preview.blend Frame 123 总 GPU 核耗时 2,295.5 → 392.4 ms（intersect_shadow 13.48×、intersect_closest 5.47×、shade_surface 3.19×）
  - 算力密集场景反超同机 16 核 CPU 4.07×：Default Cube（640×360、64 spp）达 10.84 fps（92.28 ms vs CPU 375.74 ms）
  - 单卡多进程并发扩展（N=4、80 GiB 仅占 10.1% 显存）：preview.blend 4 spp Raw PNG 达 2.012 fps（较基线 5.41×、较 16T CPU 1.38×），全量 +OIDN+IndexOB+BMP 达 1.886 fps（1.49× vs 16T CPU）
  - 数值与视觉精度闭环校验（SHIM_SYNC=1 对齐同机 CPU Cycles）：Default Cube 100.51 dB（MAE=0），preview.blend 去噪后 52.06 dB（原图 36.45 dB）、32-bit IndexOB 逐像素匹配率 99.9996%（230,399/230,400）
  - mp_31 核深度优化与 12 项 mcc 5.2 修复：转置 SMEM BVH 栈实现遍历 0 B spill、占用率 4.17%→33.3%（1,024 thr/MP），支持 4K RGBA32F EXR 透明转 MUarray 与 Blender 5.1.2 1080p LightTree 多场景 43.92–57.46 dB 对齐
- **Further Reading**: [基准实测数据](https://github.com/Hsch22/cycles_musa/tree/main/benchmarks)

### commx_musa [verified (2026-12-08)]

- **Repository**: https://github.com/Hsch22/commx_musa
- **Maintainers**: [@Hsch22](https://github.com/Hsch22)
- **Scope**: 集合通信, 多机扩展, 通信融合, 计算通信重叠, RDMA, 专家并行, 容错诊断
- **Frameworks**: PyTorch (torch_musa), MCCL, ZeRO-3 / FSDP
- **Summary**: MTT S5000（mp_31，80 GiB，MUSA 5.2+ / MCCL 2.30.4）多机通信运行时：涵盖 MTLink 机内融合 TP/SP、零 MP Copy Engine 重叠、>2 GiB ZeRO-3 多轨环形、GDAKI GIN RDMA、驱动级指针护栏与看门狗治理。
- **Verified Benchmarks & Highlights**:
  - 机内 8 卡 MTLink 融合核 Pull_V2（112–128 CTAs + mcclLsaBarrierSession）：4 MB TP AR+Residual+RMSNorm 提速 2.88×（0.1356 ms），4 MB SP RS+Residual+RMSNorm 提速 2.59×，32 MB FP32→BF16 AG 逐比特一致（max_diff=0.0）
  - 零 MP 硬件 Copy Engine 重叠（Engine A-CE，CTAPolicy=ZERO）：与 354.6 TFLOPS BF16 GEMM 并发时 64 MB AR/RS/AG 隐藏率达 100.0% / 97.9% / 100.0%（默认 MCCL 为 0%），端到端提速 1.38×–1.72×
  - 跨节点 8×400G RoCE >2 GiB 安全 ZeRO-3（Flat Multi-Rail Ring）：3.85 GB 桶在 16 卡（2 机）达 260.0 GB/s、32 卡（4 机）达 261.4 GB/s（零掉速，较 Hier2D 提速 1.80×）
  - 设备侧多机 GDAKI GIN RDMA 与 Release-Acquire LLA2A：16 卡 64 MB GIN Ring Put 达 43.60 GB/s/GPU（较 Host P2P 1.53×）、Rail Barrier 19.96 μs、World A2A 39.82 GB/s/GPU；8 卡 14 KB LLA2A 32.15 μs 逐比特无撕裂
  - 32 卡（4 机）大规模 Video DiT 端到端 100 步实训：CommX 异步信元调度（credit_window=2）达 7.712 PFLOPS（57.99% MFU @415.6T），较同步基线提速 +7.5%（22.116→20.568 s/step），Δack_to=0、ΔHWR=0
  - 1→4 机（8→32 卡）同构多机扩展扫频与 50 轮混合压测：1.47 GB Flat Ring RS 稳居 121.9–123.4 GB/s，GIN World A2A 保持 100% 扩展效率（19.15→19.17 GB/s/GPU），全量 50 轮混合压测零 RoCE ack_to 增量
  - 生产级 12-Gate 准入（全卡 MTLink、MUSA >=5.2、mt_peermem/mt_peer_mem 安全检序）与 GIL-free C++ pthread 看门狗：16 卡 8 s 故障注入 16/16 rank 落盘 fsync 快照并确定性 rc=124 退出（0 残留容器、HWR=0）
  - S5000 实机加固 MUSA 驱动级指针护栏与 50 符号 ABI：commx_validate_device_ptr（muPointerGetAttribute + muMemGetAddressRange）拦截主机/跨卡/偏移/越界缓冲，预置 MU_CTX_SYNC_MEMOPS，配负向单测与 CI
- **Further Reading**: [基准实测数据](https://github.com/Hsch22/commx_musa/tree/main/benchmarks)

### deepinfer_musa [verified (2026-12-09)]

- **Repository**: https://github.com/Hsch22/deepinfer_musa
- **Maintainers**: [@Hsch22](https://github.com/Hsch22)
- **Scope**: 推理加速, MXFP4 / FP8, MoE 算子, PD 分离, 前缀缓存, 投机采样, 基准评测
- **Frameworks**: SGLang, MATE, Mooncake, PyTorch (torch_musa)
- **Summary**: MTT S5000（mp_31，80 GiB）通用 MXFP4 TCE MoE 与 Mooncake PD 分离推理框架：无损 E8M0 因子分解、MP31 TCE FP4×FP8 MoE 内核、MUSA_USERQ=auto 死锁护栏与冻结评测，旗舰实测 DeepSeek-V4.1-Flash。
- **Verified Benchmarks & Highlights**:
  - 通用无损 E8M0 行因子分解（factor_e8m0_scales）：将任意 OCP MXFP4 权重 scale 零重排无损映射进 MP31 TCE [122, 133] 硬件窗口（cos=0.999018、MUSA Graph 0.0 误差），配 440/448 激活夹紧防 FP8 0x7F NaN
  - MP31 原生 TCE FP4×FP8 MoE 引擎（兼容 SiLU 门控与 ReLU² 非门控）：Decode MUSA Graph 较 musa_fused_moe_gemv 提速 2.91×–29.51×（T=6..96），Prefill Ragged 较 BF16 反量化提速 1.64×–2.24×（T=2K..8K）
  - DeepSeek-V4.1-Flash（476 GB）单并发 S1 实测：TTFT P50 9,907.6→494.1 ms（20.05× vs B0），Decode 17.71→81.82 tok/s（4.62×，1P:2D 非思考峰值 102.62 tok/s），12/12 文本 + 3/3 视觉全过
  - S2 c=8 混合并发与 Mooncake 8×400G RoCE PD 分离：最差卡顿 ITL max 32.5 s→105.0 ms（310×），聚合吞吐 19.08→170.14 tok/s（1P:1D，8.92×）/ 187.30 tok/s（1P:2D，9.82×），RoCE 295.5 GB/s（Δack_to=0）
  - S3 >64K 多轮 SSD 前缀复现与 S4 16K×4 长上下文：>64K R2 TTFT 40.5 s→331.9–339.7 ms（119×–122× vs B0）；S4 Wall 310.0→5.38 s（57.6×），Agg TPS 1.65→95.20 tok/s（57.7×），Cold ITL max 降 2,090×
  - 可迁移的 MP31 根因治理与负向对照：role-aware MUSA_USERQ=auto（P=0 根治多流 mudnnNonzero 死锁、D=1 保解码），P0 消除 25.1% MHC FP32 回退，实证 O1c（chunked-2K + LPM）倒退 15%–22%
  - 防作弊冻结评测器（FrozenJudge，SHA-256 锁定）与开箱复用 API：提供 12 项离线单测、真机 E8M0 零误差校验与 GitHub Actions CI，直接复用于任意 MXFP4 MoE 模型
- **Further Reading**: [基准实测数据](https://github.com/Hsch22/deepinfer_musa/tree/main/benchmarks), [MP31 推理工程经验](https://github.com/Hsch22/deepinfer_musa/blob/main/docs/mp31_inference_lessons.md)

### specserve_musa [verified (2026-12-09)]

- **Repository**: https://github.com/Hsch22/specserve_musa
- **Maintainers**: [@Hsch22](https://github.com/Hsch22)
- **Scope**: 推理加速, 集合通信, 融合算子, 投机采样, KV Cache, NVMe 卸载, 混合注意力
- **Frameworks**: SGLang, MATE, MCCL, PyTorch (torch_musa)
- **Summary**: MTT S5000（mp_31，80 GiB）多机万亿 MoE 与投机采样加速库：自适应 16 卡 TP-AR、MP31 原生 C++ WMMA 路由/FP64 RoPE 融合核、FA3 隔离护栏与 O_DIRECT 三池 NVMe 缓存，实测 Ergo 1.1T。
- **Verified Benchmarks & Highlights**:
  - 16 卡按包长自适应分级 AllReduce（CommX v2.1，csrc/hier_ar.mu）：T<=16 走零栅栏 MTLink Pull + RING_LL（96.7 μs，1.90× vs v2），T>16 走 G=48 Push-WRITE + 1-RTT P2P（5.85× vs Ring）；Dual AR+ResNorm 5.64×、FP32 Embed AR 26.7×，替代存在 SLC NaN 缺陷的 AOT AR
  - MP31 原生 C++ 融合核（csrc/infer_kernels.mu，22 符号 ABI 真机通过）：TCE WMMA Split-K FP32 累加路由（Top-8 100% 精确一致、2.30×–2.43×；实证纯 BF16 路由掉至 97.2%），融合 QK-Norm+FP64 RoPE 提速 48.8×（消除 1M 上下文 6.83% 相位漂移），4 组 MoE C++ 辅助核 3.57×（-126 核/步）
  - 4 KiB O_DIRECT 预分配三池 NVMe 前缀缓存（BlockNVMeStorage，Full+SWA TRAILING_PAGES+Draft）：16 线程免 GIL pread/pwrite 直通锁页 DRAM，32K 读达 7,268 MB/s（较 HiCacheFile 5.23×）、写 1,336 MB/s（1.40×），32K 清空/重启回捞 TTFT 8,471→316–319 ms（26.5×–26.8×）
  - Amazon-FMR/Ergo 1.1T MXFP4 + DSpark（16× MTT S5000，1M 上下文）端到端提速：单流 n=1 解码 13.85（PP2）→21.41（B0）→39.43 tok/s（O4_v21，2.85× vs PP2 / 1.84× vs B0），TTFT 降 43%（170.9–174.5 ms），ITL P50 降 46%（78.0 ms）
  - 高并发与 64 请求混合压测零错误：n=16 聚合 54.5→453.5 tok/s（8.32× vs PP2、2.49× vs B0），n=32 达 645.8 tok/s（2.86× vs B0、40.4 tok/s/GPU）；64/64 持续压测 0 NaN、GPU 利用率 97.0%、RoCE Δack_to=0
  - 根治 Hybrid-SWA + 投机采样底层故障：FA3MetadataCache 隔离修复 MUSA FA3 全局 _CURRENT_BACKEND 劫持导致的 #cached>0 100% NaN/非法访存，预热静态工作区消除 630→63 次 MUSA Graph KernelFill 泄漏（40×）
  - 完整可复用工程资产：含 10 条 MP31 万亿模型第一性原理排障实录、真机算子/Linux O_DIRECT 压测脚本、6 项离线单测与 GitHub Actions CI
- **Further Reading**: [基准实测数据](https://github.com/Hsch22/specserve_musa/tree/main/benchmarks), [MP31 万亿 MoE 排障实录](https://github.com/Hsch22/specserve_musa/blob/main/docs/mp31_trillion_moe_lessons.md)

### cngpu-kit [verified (2026-12-09)]

- **Repository**: https://github.com/cngpu/cngpu-kit
- **Maintainers**: [@spyzss](https://github.com/spyzss)
- **Scope**: Agent 工具链, 能力发现, 诊断工具, 回归矩阵, 性能剖析, ELF 审计, 基准评测, 知识库
- **Frameworks**: MUSA, PyTorch (torch_musa), vLLM, SGLang, Warp, Blender Cycles, MCCL
- **Summary**: 面向 AI Agent 的国产 GPU 统一 CLI + SKILL.md 底座（零外部依赖纯 Python，MTT S5000 为首个完整卡包）：整合 19 项可复用轮子发现（cap）、21 条已知坑可执行 4 态矩阵（selftest）与修复（fix），支持 s5000_opt 委托与 cngpu.yaml 聚合。
- **Verified Benchmarks & Highlights**:
  - 通用底座 + 按卡分包（data/mtt_s5000/）：cngpu cap {search,show,check} 收口 MTT S5000 全部 19 项现成轮子（s5000-infra 9 个算子核包 + s5000_opt + s5000-sim-lab 视觉/wheel/Replicator + 社区 4 仓），实时探测本机可用性并返回安装命令、最小调用片段与现成验证命令
  - cngpu selftest（可执行 errata 版本矩阵）：14.6 秒真机跑完 MTT S5000 21 条 errata，严格 4 态判定 + 阳性标定闸门（未标定探针绝不产出 absent），附完整驱动/mcc/MUSA SDK 版本坐标与 --diff 跨版本比对，内置 5.2.0-server 基线快照（9 present 实证）
  - cngpu fix {show,apply,verify}：将 21 条修复从散文转为可执行 env、编译 flags 与 s5000-infra/s5000-sim-lab git 补丁，真机 fix verify 实测 5 条（LLM-001/002、SIM-003、MCC-002、MCC-006）从 present 翻转为 absent
  - 零重复能力委托 + cngpu opt + cngpu.yaml：装有 s5000-infra 时 doctor/profile 自动委托 s5000_opt 作为单一事实源，cngpu opt 驱动 S5000_OPT_ENABLE 校验与 MUSA Graph 预算规划，cngpu cap/catalog 动态聚合各仓 cngpu.yaml（含 provides）
  - 全命令统一 --json 信封（含 main() 全局兜底杜绝裸 traceback）与语义退出码（0/1/2/3/4/124），SKILL.md 顶部提供 4 行意图路由表
  - cngpu run / bench-ab / inspect-elf / verify-media：advisory flock 互斥租卡与进程组回收、暖缓存交替 A/B 压测、纯标准库 MTGPU ELF + __CLANG_OFFLOAD_BUNDLE__ ABI/spill 审计与无头渲染验收
- **Further Reading**: [Agent Skill (SKILL.md)](https://github.com/cngpu/cngpu-kit/blob/main/SKILL.md), [MUSA 5.2.0 基线矩阵](https://github.com/cngpu/cngpu-kit/blob/main/baselines/s5000-musa520-2026-12.json)

### magi2-kit [verified (2026-12-30)]

- **Repository**: https://github.com/cngpu/magi2-kit
- **Maintainers**: [@spyzss](https://github.com/spyzss)
- **Scope**: 视频生成, 音画同步, 模型量化, MoE 推理, 融合算子, 注意力加速, 流式卸载, WebUI 服务
- **Frameworks**: LightX2V, PyTorch (torch_musa), MATE, Triton, Qwen3.5, TurboVAE, EarVAE
- **Summary**: MTT S5000（mp_31，80 GiB，MUSA 5.2）原生 482B 音画大模型 MAGI-2 全栈瘦身与加速工具库：899→250 GiB、1/2/4/双4/8 卡全满贯、8 卡 33s 出片、4 卡直出 720p/10s 与零依赖中文 WebUI。
- **Verified Benchmarks & Highlights**:
  - 低内存流式量化（24 GiB 分片峰值 RSS <0.95 GiB）：精准保留 3.8% 敏感骨干，支持 FP8-b128（467 GiB）、非对称 W13-FP4/W2-FP8（335 GiB）、H128+MSE FP4（267 GiB）与 212 s 增量 FP8 骨干（~250 GiB）
  - 8× MTT S5000（s5000-8x-quality）：540p/5.2s 热态 43.1 s（FA3）/ 41.0 s（Sage）/ ~33 s（Sage+TaylorCache，28.9 s DiT，~110 条/时），vs 原版 BF16 SSIM 0.876 / PSNR 23.0 dB / 音频 Log-Mel 余弦 0.995
  - 720p/10s/25fps（250 帧、227,261 token）长视频全线提速：解除非 128 对齐 SageAttention 限制单算子快 1.66×，端到端 622.2 s → 490.8 s（Sage）→ 357.7 s（Sage+TaylorCache，1.74×，vs Sage SSIM 0.905 / 音频 0.991）→ 310.7 s（Sage+渐进，2.00×）
  - 1 / 2 / 4 / 双 4 卡全满贯：4 卡 s5000-4x-720p 仅 47.08 GiB/卡直出 720p/10s/25fps（758.0 s）；单机双 4 卡并发零干扰（168.1 s / 168.1 s）；2 卡流式 386.0 s（较原版 8 卡 BF16 快 2.26× 且与 4/8 卡 FP4 逐像素一致 PSNR=∞）；仅 1 张 S5000 46.81 GiB 独立跑完 482B（694.9 s，快于原版 8 卡 BF16）
  - 原生 mp_31 C++ 融合核（magi2_mp31_ops.mu）+ 非侵入式分块 per_token_quant_fp8（4.30→0.99 GiB 逐位一致）+ 原地 SageAttention（-3.03 GiB）+ 24 GiB rank-0 解码保护（规避 MUSA MCCL 并行解码挂死）
  - 全原生多模态能力实机验收（文生、首帧 I2AV、声音克隆、人像+声音双参考、竖屏 9:16 720p/10s）与零依赖常驻中文 WebUI/HTTP 服务（magi2-kit serve，支持 SIGTERM 优雅排空队列与 293/293 CPU 单测）
- **Further Reading**: [真机视频与实测展示页](https://cngpu.org/magi2-kit/)

## Official / Upstream Reference Repositories (Informational)

- **[torch_musa](https://github.com/MooreThreads/torch_musa)** (`PyTorch 后端`): PyTorch 的 MUSA 后端，摩尔线程 GPU 上几乎所有上层框架都建在它之上。
- **[torchada](https://github.com/MooreThreads/torchada)** (`CUDA 兼容`): torch_musa 的 CUDA 兼容层：import 一次，torch.cuda.* 代码不用改就能跑在摩尔线程 GPU 上。
- **[vllm-musa](https://github.com/MooreThreads/vllm-musa)** (`推理服务`): vLLM 的官方 MUSA 版本，附新模型镜像和部署配方。
- **[sglang](https://github.com/sgl-project/sglang)** (`推理服务`): SGLang 上游推理引擎（含 MUSA 后端支持），提供 RadixAttention 前缀缓存与 HiCache 分层卸载。
- **[mate](https://github.com/MooreThreads/mate)** (`Attention, GEMM`): MUSA AI Tensor Engine：面向 S5000 的 Attention / GEMM 算子库，兼容 flash_attn_3、flash_mla、deep-gemm、flashinfer 等接口。
- **[mutlass](https://github.com/MooreThreads/mutlass)** (`算子模板`): MUSA 版 CUTLASS：线性代数模板库，写自定义 GEMM 类算子的基础。
- **[triton_musa](https://github.com/MooreThreads/triton_musa)** (`内核 DSL`): Triton 编译器与语言的官方 MUSA 后端，把 Python 编写的 Triton 内核编译到摩尔线程 GPU。
- **[tilelang_musa](https://github.com/MooreThreads/tilelang_musa)** (`内核 DSL`): TileLang 的 MUSA 深度适配版，改了编译流水线以面向 MUSA 工具链，用来写高性能内核。
- **[MT-DeepEP](https://github.com/MooreThreads/MT-DeepEP)** (`专家并行`): DeepEP 的 MUSA 版本：MoE 专家并行的高效通信库。
- **[mccl](https://github.com/MooreThreads/mccl)** (`集合通信`): MUSA 多卡集合通信库（对应 NCCL）：all-reduce、all-gather、reduce-scatter 等。
- **[mtucx](https://github.com/MooreThreads/mtucx)** (`点对点通信, RDMA`): UCX 的官方 MUSA 后端：支持 musa_copy / musa_ipc 传输与 MUSA 5.3 Cross-OS Fabric VMM 点对点内存通信。
- **[mixl](https://github.com/MooreThreads/mixl)** (`KV Cache 传输, PD 分离`): NIXL 的官方 MUSA 后端：基于 mtucx 面向 PD 分离推理与异构存储的 KV Cache 点对点传输引擎。
- **[MT-TransformerEngine](https://github.com/MooreThreads/MT-TransformerEngine)** (`FP8 训练`): 基于 TransformerEngine 与 torch_musa 的训练加速库，提供 DeepSeek-V3 同款 FP8 block-scaling 训练方案。
- **[Megatron-MUSA-Titan](https://github.com/MooreThreads/Megatron-MUSA-Titan)** (`大规模训练, RL`): 基于 Megatron-LM 的万卡级 1T+ 参数预训练与 RL 训练 infra，RL 用 SGLang 做 rollout。

## Other 摩尔线程 (Moore Threads) Cards

- [摩尔线程 MTT S4000 (已点亮)](https://cngpu.org/cards/mtt-s4000/index.md)
- [摩尔线程 MTT S80 (待点亮)](https://cngpu.org/cards/mtt-s80/index.md)

## Related Machine-Readable Endpoints

- Site index for LLMs: https://cngpu.org/llms.txt
- Full knowledge base for LLMs: https://cngpu.org/llms-full.txt
- Structured JSON dataset: https://cngpu.org/data/cards.json
