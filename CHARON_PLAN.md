# Charon — 研发规范（2026-12-07）
状态：用户确认的研发路线；不是功能实现报告。版本保持 0.1.0-dev。目标 PJZ110 / SM8750 / ARM64 / 4K / ColorOS 17；其他设备仅在证据支持时扩展。

## 架构和范围
以 OnePlus OSS/OKI 为基础，目标 6.6.163+ 兼容 LTS，选择性移植 6.12+ 特性；不以版本号替代 ABI。保留原厂驱动、热保护、权限、固件、审计与安全恢复。CNA 是工程规范而非驻留组件：原生接口优先，用户态组件留在用户态，按需执行，可回退模块化部署，默认不直接修改 system/vendor。CCG 是全工程兼容性门禁，尚待实现自动检查。所有新增名字为内部工作名称，不是已实现产品。
- CPU：WALT/HMBIRD 原厂基线；SCX、SLIM、BORE、EEVDF、EXT_GROUP_SCHED 独立候选；Shadow Tick、CASS、NAP、Cambyses、Reflex、Vorpal 等待公开源码审计。Oryon 拓扑/cache locality、IRQ、Uclamp、DVFS、Power HAL、AutoFDO/ThinLTO；不更名上游。
- 内存：ZRAM/Writeback 参考；ZSWAP 独立；memcomp/SDDC/ZMS 未核实；MGLRU、DAMON、KSM、THP、PSI、LMKD、memcg、LZ4/LZ4KD/LZ4KDS/ZSTD、异步压缩按实测选择。
- 网络/存储：BBRv1/v3、Brutal、CUBIC、FQ/FQ_CODEL/CAKE/PIE/CoDel、HTB/SFQ/TBF/NETEM、IP_SET、IPv6 NAT、WireGuard、TUN/TPROXY；ADIOS/BFQ/Kyber/MQ-Deadline、F2FS 压缩及 GC/统计、NTFS3/ACL、TMPFS ACL/XATTR、UFS PM。移动网络稳定性与能耗同验。
- 虚拟化：先保留 Gunyah，KVM/EL2 条件实验；VirtIO/VHOST/VSOCK、VFIO、MMIO、IRQFD、IOEVENTFD 依赖硬件。Docker/LXC/DroidSpaces：Namespaces、SYSVIPC、POSIX_MQUEUE、Cgroup、Seccomp、OverlayFS、DEVTMPFS、BINFMT_MISC、VETH/Bridge/NAT、checkpoint/restore、可选 thin provisioning。NTSYNC/Futex/FUSE、Wine/Winlator/Box64/FEX 需匹配用户态。
- 低功耗：CPUIdle、Runtime PM、Wakeup Source、Lazy RCU、timer coalescing、workqueue、IRQ、CPU/GPU DVFS、UFS、ZRAM 写回；ReKernel/ReKernelX/SM_IDLE 待审计。禁止关闭原厂温控，事件驱动，单一控制权。
- Root：KernelSU/Next、SukiSU Nova/Ultra、ReSukiSU、BakaSU、KowSU Pro、Magisk、APatch；FolkPatch 参考。单一授权栈；保留真实权限与审计。SUSFS 仅限正常文件系统兼容、内存/并发、资源消耗与诊断，不提供隐藏注入或绕过第三方检测。
- NyaZygisk 优先作为公开 API 兼容研究候选，固定版本后审计许可、Android 16/17、LSPosed 正常加载、用户态 ART/JNI、授权和安全回退。内核辅助限于合法资源管理/诊断，非隐蔽注入。
- PatchNest：Existing Runtime、Native Built-in、标准 LKM、已有 Image Patched 实例适配；后端互斥，签名/来源/KMI/权限/生命周期验证；不自动加载陌生代码，不绕过硬化。
- CML：NoMount、NoMount Suite、Mountify、Hybrid Mount、meta-overlayfs、Magic Mount/Rust 候选；MountSerial 名称/上游待确认。单活动元模块；兼容正常文件部署、ELF/linker、EROFS/F2FS/EXT4、生命周期、事务更新与回退。不将规避检测作为目标。
- CGDM：KGSL/GMU/IOMMU/DMA-BUF/fence/devfreq 优化，Mesa Turnip 可自主构建；Qualcomm 闭源 UMD 仅合法取得二进制适配。上游固定版本、适配、自动编译、ABI/Vulkan/EGL/GLES 验证、候选模块、真机验收、签名发布。原厂默认，应用级测试先行；不修改系统分区，不承诺无重启热切换。
- CRE：NPU 超分/插帧为重点，先视频 ANVIL，空间超分，再经授权游戏适配；GSR 2 GPU 时序超分、QNN/HTP、RIFE 候选。SCX/WALT/HMBIRD 帧感知反馈，CPU/GPU/NPU 分工，Fence/共享缓冲区按实际兼容性使用；保护内容不可越权访问。不可把静态超分或视频插帧当全局游戏能力。
- CHS/CEP/CMR：仅针对支持的异构计算任务进行后端协调、能效预测和模型执行；不自动迁移任意 CPU 代码，不常驻 NPU，不重复建立守护进程。CMR 服务图形需求，通用 AI Agent 非本期核心。
- Fusion Control：Rust CLI/核心、TypeScript/Svelte 候选离线 WebUI、SDK、本地授权接口；真实 capability 状态、只读优先、事务、显式确认、日志与安全回退。原厂接口优先，禁止虚构运行数据。

## 工程阶段和退出条件
| 阶段 | 工作 | 退出条件 |
|---|---|---|
| 0 | OEM 基线、LTS、KMI | pinned OKI 全量构建，目标固件符号证据，独立基线 |
| 1 | CCG、SUSFS 正常兼容、Root/元模块 | 单后端、授权、文件系统与生命周期回归 |
| 2 | 容器、VM、NTSYNC、KPM | exact ABI、实际容器/guest、受信扩展测试 |
| 3 | CPU/内存/网络/存储/待机 | 独立配置、原厂接口、实测能效与延迟 |
| 4 | KGSL、Turnip、CGDM/CML | UMD/KMD/固件一致，应用级运行、回退 |
| 5 | NPU/GPU Render、SCX | 先视频，再空间超分，再游戏；画质/延迟/能耗 |
| 6 | CHS/CEP/CMR | 单一资源控制权、无空闲额外负载 |
| 7 | WebUI/CLI/SDK、自动更新 | schema、权限、离线、事务及诊断 |
| 8 | 发布 | 目标真机、完整回归、恢复、可复现构建 |

可并行研究和独立构建；Phase 0 是正式源码合入的依赖。不改变当前 Agent 分支、源代码、版本、发布策略。使用独立 PR，公开来源、固定 revision、许可证、回退条件及证据。现有 P0–P10 是历史任务编号，不改已有编号；新阶段是全局依赖视图。

## 仓库职责
Charon：内核源码；OnePlus13-kernel：构建、配置、ABI、CCG 机器约束；Fusion-Control：规范、用户态和管理；PatchNest/KernelPatch-Public：受信扩展。Charon-Graphics 与 NyaZygisk/NoMount 独立 fork 为后续候选，本文不自动创建。上游和专有实现不得混为可重编译源码。

## NPU research track (2026-12-09 scope clarification)
NPU remains an explicit planned workstream for both 6.6 and 6.18, not excluded or frozen, and not a prerequisite for basic daily-use builds. Preserve existing CRE/CHS/CEP/CMR requirements: SM8750 Hexagon/HTP and QNN compatibility, on-demand runtime, model quantization, video interpolation and spatial super-resolution first, then authorized per-game integration, CPU/GPU/NPU frame coordination, DMA-BUF/AHardwareBuffer/fence synchronization, thermal/energy budgeting, fallback and independent benchmarking. Existing ANVIL/GSR/RIFE candidates remain research inputs, not device-validated capabilities. No promise of global frame generation or arbitrary CPU-to-NPU migration. Report implementation, build and device evidence separately; NPU tasks do not block other subsystem work.

## Native 6.18 donor priority (2026-12-09 correction)
OnePlus 16 (PYB110; community stock kernel evidence 6.18.21-android17-5) is the priority native-generation vendor-source research target. OnePlus 15/15T SM8850 uses 6.12 and remains an intermediate API reference only. OnePlus 13 SM8750 remains the hardware/firmware authority. The paginated public OnePlusOSS repository and manifest listings did not expose a verified OnePlus 16 source/manifest at audit time; do not claim that it has been imported. Use ACK android17-6.18 as core, reviewed existing port/forks and pinned OEM 13/15 files until authentic native 6.18 donor sources can be identified. Never replace hardware-specific firmware, device trees, modem or trusted-world interfaces on the basis of kernel generation alone. Previous CNSS2/IPA/VNET candidate retained for independent validation.

## Two maintained kernel lines and memory promotion (2026-12-10 Beijing handoff)
- Charon 6.6 stable lane: OnePlusOSS 6.6.118 `e1b346b6b4f4096eb342ae3684838a942fd6f6c4` is the current fixed OEM baseline; 6.6.163+ remains a forward-compatibility target, not the current base. Keep the OnePlus 13 vendor/firmware pairing. Charon-Next is an independent Android 6.18 LTS port; do not substitute its vendor modules for the 6.6 line.
- Memory progression: M04H actual slot ownership, transaction/revalidation and release; M04I complete physical memory accounting; M05 compressed writeback, batching and GC on authorized encrypted storage; M02 bounded asynchronous compression; M06 OEM reclaim compatibility; M07 isolated KUnit and guest verification; M08 default choice only after data integrity, concurrency, recovery, net physical savings and latency/energy evidence. These workstreams may run independently where their prerequisites allow. No trustworthy isolation-domain identity means no cross-application base-page sharing. Normal LZ4 remains the default. An independent LZ4KD+SDDC design is not the same implementation/format as a proprietary LZ4KDS backend.
- Promotion: publish no device candidate solely from configuration or object evidence. Retain source locks, verified guest integrity, exact CRC plus layout and required OEM module checks, device recovery and real 24 h / 72 h / 7 d acceptance before daily-use release. Track the live results in STATUS.md.
