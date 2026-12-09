# Feature inventory and acceptance matrix

状态：全部为规划，除非 STATUS.md 提供对应证据。以下功能名称不是承诺同一内核或每个 Root 框架都能同时支持。每项需记录 source / build / runtime / constraints；未核实使用 unknown，不写成否。

## RCL / Root

| ID 前缀 | 目标 |
|---|---|
| root.detect | KernelSU, KernelSU Next, SukiSU Nova/Ultra, ReSukiSU, BakaSU, KowSU Pro, Magisk, APatch；可扩展 Adapter |
| root.profile | 现有框架的 App Profile、Root Profile、UID/GID、groups、capabilities、SELinux context 合法配置 |
| root.grants | 临时授权、有效期、ADB root、Shell SU、管理器身份验证与授权审计 |
| root.modules | 模块列表、启用/禁用、安装/卸载、更新、冲突、依赖、启动顺序及诊断 |
| root.extensions | Nova 公开扩展能力面审计；SUSFS 版本/能力/文件系统兼容性；挂载生命周期、黑名单、真实安全日志诊断 |
| root.integration | 第三方管理器公开接口、Zygisk/LSPosed 状态诊断；不冒充或绕过管理器 |

CPU/UTS/version 模拟仅在合法隔离测试或虚拟机中；不实现对真实设备的安全状态伪造、审计伪造、完整性检查绕过。不同 Root 授权机制不应被通用模块越权替换。

## KPM / Catalog

| ID 前缀 | 目标 |
|---|---|
| kpm.backend | Existing Runtime、Native Built-in、LKM、Image Patched adapter，互斥并自动探测 |
| kpm.manage | 已授权且受信的扩展列表、版本、详情、参数、动态加载/卸载、事件、开机加载 |
| kpm.safety | 签名、来源、ABI/KMI、依赖、生命周期、隔离、异常回退、审计、安全模式 |
| kpm.catalog | 多 HTTPS 目录、搜索、分类、下载、版本、更新、离线导入、回退；完整性及信任链验证 |
| kpm.compat | Nova Bridge v2、KernelPatch、KPatch-Next、FolkPatch 的公开 ABI 兼容性研究；不强制所有任意 KPM 兼容 |

## 内核功能（Fusion Kernel 项目负责源码与构建，Fusion Control 负责能力探测和配置）

| 类别 | 目标能力 |
|---|---|
| 基础 | ARM64/4K、Linux 6.6.163+ 兼容基线、完整 OKI/KMI、标准 LKM、BTF、ThinLTO、AutoFDO |
| 调度 | WALT/HMBIRD、SCX/SLIM/EXT_GROUP_SCHED、BORE、周期/非周期/超时队列、关键线程、流水线、独占、deadline、boost、统计；Shadow Tick 等价功能研究 |
| 调度研究 | CASS、NAP、Cambyses、Reflex、Vorpal、Oryon 优化；名称与实际公开源码待核实 |
| 内存 | swap、ZRAM/Writeback/多压缩、ZSWAP、memcomp、SDDC v2、ZMS、KSM、THP、LZ4/LZ4KD/LZ4KDS/ZSTD、memcg、异步压缩与限额；私有实现待核实 |
| VM | KVM、MMIO、VFIO、Gunyah、IRQFD、IOEVENTFD、VirtIO block/PCI/MMIO/net/fs/console/balloon/mem/input/pmem/IOMMU/vsock、VHOST net/vsock/IOTLB；平台驱动需实测 |
| 容器 | UTS/PID/USER/NET/IPC namespace、SYSVIPC、POSIX_MQUEUE、cgroups CPU/PIDS/memory/freezer/BPF/device（按 v1/v2 对应机制）、seccomp、OverlayFS、DEVTMPFS、BINFMT_MISC、VETH、bridge/netfilter、NAT、checkpoint/restore、可选 thin provisioning |
| Windows | NTSYNC、Futex/PI、FUSE、THP、IPC；Wine/Winlator/Box64/FEX 实际测试；图形依赖用户态 |
| 网络 | BBRv1/v3、Brutal、CUBIC、CAKE、PIE、FQ/FQ_CODEL/CoDel、NETEM、HTB/SFQ/TBF、IP_SET、IPv6 NAT、WireGuard、TUN、TPROXY |
| 存储 | ADIOS/BFQ/Kyber/MQ-Deadline、F2FS 压缩（LZO/LZO-RLE/LZ4/LZ4HC/ZSTD）、I/O 统计、NTFS3/ACL、TMPFS ACL/XATTR |
| 功耗 | ReKernel/ReKernelX、Lazy RCU、SM_IDLE、后台保活、功耗与温控监控；原厂热保护不可禁用 |
| 诊断 | 真实内核版本、IKCONFIG、KMI/ABI/CRC、驱动状态、启动日志、性能监控、配置事务和回退 |

默认设计：HMBIRD+WALT、ZRAM+Writeback、Runtime auto、KPM 扩展默认不自动加载、原厂温控；其他算法先验证再启用。BBRv3/ADIOS 是候选调校配置而非无条件默认。NoMount/Mountify 只作为正常模块挂载实现的兼容性研究。

## 产品功能

总览、权限、扩展、KPM 商店、模块、调度、内存、网络、存储、虚拟化、功耗、兼容性、监控、诊断、恢复、设置。单一启动 ZIP、离线 WebUI、CLI、SDK、配置导入/导出、按能力生成 UI、显式操作确认、错误原因、回读、独立更新。没有真机证据不得显示已支持。

## 每项验收

- 公开来源/许可证与固定 revision；私有行为仅研究、不得声称复刻。
- 目标 Kconfig / 真实 binary / ABI 证据（如适用）。
- Provider 的只读探测、输入边界、权限、冲突、故障行为。
- 在目标内核真实运行与回退；虚拟化实际启动 guest，容器实际运行进程并验证隔离。
- 记录 tested device / firmware / kernel / root / evidence；未实测标 unknown。


## Charon 研发规范（2026-12-07）
以 [CHARON_PLAN.md](CHARON_PLAN.md) 为新增跨工程规划，[COMPATIBILITY.md](COMPATIBILITY.md) 为冲突及证据门禁，[BENCHMARKS.md](BENCHMARKS.md) 为验收；与历史规划冲突时采用更严格的安全/兼容约束。均为规划，真实进度见 STATUS.md；不改变现有 P0–P10 编号或版本。

## NPU research track (2026-12-09 scope clarification)
NPU remains an explicit planned workstream for both 6.6 and 6.18, not excluded or frozen, and not a prerequisite for basic daily-use builds. Preserve existing CRE/CHS/CEP/CMR requirements: SM8750 Hexagon/HTP and QNN compatibility, on-demand runtime, model quantization, video interpolation and spatial super-resolution first, then authorized per-game integration, CPU/GPU/NPU frame coordination, DMA-BUF/AHardwareBuffer/fence synchronization, thermal/energy budgeting, fallback and independent benchmarking. Existing ANVIL/GSR/RIFE candidates remain research inputs, not device-validated capabilities. No promise of global frame generation or arbitrary CPU-to-NPU migration. Report implementation, build and device evidence separately; NPU tasks do not block other subsystem work.
