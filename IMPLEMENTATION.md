# Fusion Control — 实现规格 v0.1

状态：初始化 / 尚未实现运行时功能  
更新：2026-12-06  
本文是项目需求与验收的规范性来源。后续开发者及 Agent 应先阅读本文、FEATURES.md、ROADMAP.md、UPSTREAMS.md 和 STATUS.md；不要把规划、上游能力或 CI 成功当成真机验证。

## 1. 目标与边界

Fusion Control 是 Android 内核功能兼容层（Root Compatibility Layer / RCL），不是新的 Root 框架，不替换现有 Root 管理器。用户可通过一个普通启动模块、离线 WebUI、CLI 或经授权的第三方 API 管理受支持的内核能力。Root 权限和应用授权仍由已安装的 Root 框架负责；不伪造授权、身份、安全状态或审计记录。

- 目标平台首先为 OnePlus 13 / PJZ110 / SM8750 / ARM64 / 4K pages / ColorOS 17，24 GB RAM + 1 TB 的设备配置作为容量设计参考。实际固件版本、KMI 与模块 CRC 须从目标设备确认。
- Fusion Kernel 目标 Linux 6.6.163 或较新兼容版本，不以提高版本号替代原厂兼容性。
- 兼容其他 Android 设备与内核是可扩展目标；不能承诺每种设备均具备全部功能。
- 对齐 SpiderDroid 6.6.163 AK3、Sakura v0.2.1 AK3 的可验证功能，以及 SukiSU Nova 的公开能力面；额外补齐虚拟机和容器能力。
- 闭源原创功能仅进行公开资料研究和合法独立等效设计，不声称还原私有源码或专有算法；未知功能保持待核实。
- 使用 GPL 兼容的内核集成和明确授权的上游代码；发布应保留各自许可证、来源与修改记录。

## 2. 架构

```text
WebUI / CLI / third-party client
          |
  Fusion Control Protocol
          |
 Capability Registry + Policy + Transaction Engine
          |
 Existing root authorization / Root Adapter
          |
 Provider selection (per capability)
    | Existing API (sysfs, sysctl, netlink)
    | Existing runtime adapter
    | Supported programmable interfaces (eBPF)
    | Native kernel provider / matching standard LKM
          |
 Fusion Kernel or another compatible kernel
```

管理界面与底层功能分离；单个 Provider 的不可用不得阻止其他独立功能。内核控制代码用 C，用户态核心及 CLI 优先 Rust，启动脚本 POSIX Shell，WebUI 暂定 TypeScript + Svelte。技术栈为初始设计决策，允许通过 ADR 修订。用户态组件应尽量按需执行、事件驱动，不常驻轮询；本地控制不依赖网络或远程 CDN。

## 3. 能力与权限

每个 feature 使用稳定的 ID、schema_version、provider、supported、enabled、requires_reboot、dependencies、conflicts、permission、verification、last_error。可用性由实际探测确认，不由 Root 框架品牌或版本字符串猜测。将不支持、未知、禁用、启用、需要重启、冲突、失败明确分开。

操作分为只读查询、可回退配置、需要重启、不可安全回退四类。所有写入默认关闭，必须满足现有授权、参数范围、依赖及冲突检查；执行后读回核验。事务失败只能回退已知安全且已经保存的状态，不得承诺可恢复任意内核错误。配置文件与日志不得包含凭据、Token、设备唯一标识或未经脱敏的个人数据。

第三方管理器通过公开稳定 CLI 或本地认证接口访问；不直接修改其他管理器私有数据库，不冒充管理器，不代替授权。不同 Root 框架提供的接口不同，部分能力只读或不可用属正常结果。

## 4. Root 兼容

目标：KernelSU、KernelSU Next、SukiSU Nova/Ultra、ReSukiSU、BakaSU、KowSU Pro、Magisk、APatch；FolkPatch 主要作为 KernelPatch/LKM Runtime 参考及可验证后端。其他实现通过 Adapter 扩展。每次只使用一个有效的 Root 授权栈，不重复加载 Root Core。

适配范围：框架识别、版本和能力查询、模块列表及状态、合法 App/Root Profile 接口、UID/GID/groups/capabilities/context 的官方授权配置、临时授权、ADB root、Shell SU 管理、权限审计、模块生命周期、黑名单与冲突检查、合法管理器身份验证。

Nova 的 CPU/UTS/version、AVC、mount、SELinux 等扩展逐项审计。真实硬件、安全状态、完整性与审计信息应保留；模拟功能仅用于明确隔离、授权的测试或虚拟机环境。不得提供绕过应用风控、认证、完整性检测、隐藏注入或伪造安全日志的功能。SUSFS 仅做实际版本、能力、正常文件系统兼容性与诊断接口的审计，不能把第三方安全检测绕过作为验收目标。

## 5. KPM / PatchNest

复用 PatchNest 管理端及 KernelPatch-Public，不重新实现另一套 SU。统一后端：Existing Runtime、Native Built-in、标准 LKM、传统 Image Patched（只适配已存在实例，不自动修补 boot）。优先复用已经验证的现有 Runtime；后端互斥；无兼容后端则显示不可用。

目标能力：受信模块的列表、详情、版本、签名及来源验证、参数、加载、卸载、开机策略、依赖及冲突检测、隔离、审计、更新、回退、ABI/KMI 探测。加载须满足目标内核正规模块加载权限、签名与 ABI 约束。仅对已审计、授权的扩展开放；不绕过内核硬化、安全策略、模块签名或受保护符号约束。无法保证代码生命周期安全时禁止动态卸载，使用重启移除。单一 KSU/APatch/Magisk 模块 ZIP 可承载适配器和经过验证的 LKM；不能保证任意 stock/GKI 内核可加载。

目录服务支持离线导入、可配置 HTTPS catalog、签名清单、哈希、版本选择、更新、回退及兼容约束。默认不自动下载或执行陌生内核代码；不能以哈希单独代替签名与信任链。Nova 在线 KPM 商店仍未核实，不把该项归为 Nova 已验证功能。

## 6. 内核 Provider

优先现有 SysFS/Sysctl/Netlink/标准接口，再可编程接口、标准 LKM，最后内核源码集成。KPM 不是通用基础设施的强制依赖。使用硬件、调度、内存、网络、存储、虚拟化、容器、功耗、诊断独立 Provider。

- 调度：原厂 WALT/HMBIRD 默认；SCX/SLIM 独立构建候选；保留 fair 回退。两种策略编号 7 的冲突须先解决再声明共存。BORE 按需可选，研究公开的其他算法；不得在同一运行路径强行堆叠。
- 内存：ZRAM/Writeback 为参考默认；memcomp+SDDC/ZMS 是独立实验候选；ZSWAP 独立选项；不假定互斥机制可共存。THP、KSM、压缩算法、写回限额按测试结果配置。24 GB RAM 与 1 TB 存储不代表可以无限分配或忽略功耗和闪存耐久。
- 网络：BBRv1/3、TCP Brutal、CUBIC、FQ/FQ_CODEL、CAKE、PIE、IP_SET、IPv6 NAT、WireGuard、TUN/TPROXY，按实际编译功能开放；不自动改变用户网络连接。
- 存储：ADIOS、BFQ、Kyber、MQ-Deadline、F2FS 压缩及统计、NTFS3，保留数据一致性和原厂驱动。
- 虚拟化：KVM、Gunyah、VirtIO/VHOST、NTSYNC；Docker/LXC/DroidSpaces 所需 Namespace、Cgroup、IPC、网络、OverlayFS。Host 配置存在不等于设备节点可用或 guest 启动；必须实际验收。
- 功耗：原厂温控及安全限额保持有效；公开 ReKernel 等补丁逐项审计；不强制高频或禁用温控。
- 诊断：内核真实版本、ABI/KMI、模块加载、编译配置、调度和资源统计、故障记录、回退提示。

## 7. 启动模块

目标产物 Fusion-Control.zip，包含 module.prop、customize.sh、post-fs-data.sh、service.sh、uninstall.sh、bin/、adapters/、providers/、runtime/、schemas/、config/、profiles/、webroot/。安装适配依赖框架提供的合法模块机制，不自动刷写分区。

状态机：INIT → DETECT → DISCOVER → VALIDATE → LOAD → APPLY → VERIFY → READY；任意阶段失败进入 DEGRADED 或 SAFE_MODE。只读探测先于配置应用；失败阶段可定位；重启计数和事务日志持久化且脱敏。避免阻塞 Android 启动；卸载恢复本模块安全可恢复的变更，不删其他模块数据。未完成真实安全机制前不发布可刷模块。

## 8. WebUI / CLI / SDK

WebUI 信息架构：总览、权限管理、扩展中心、KPM 商店、模块管理、CPU、内存、网络、存储、虚拟化、功耗、兼容性、监控、诊断、恢复、设置。无能力则禁用并显示原因；不显示虚构运行数据，不把构建配置冒充运行状态。提供配置预览、校验、应用、日志、撤销、需要重启提示。WebUI 应通过受限本地 RPC/CLI 与后端通信，不拼接未经验证的 shell 命令。

初始 CLI 设计（接口规划，尚未实现）：fusionctl status; capabilities; feature get <id>; plan <profile>; apply <plan>; diagnostics; runtime status。默认只读，写操作需要显式授权；第三方 SDK 复用相同协议。协议兼容策略见 PROTOCOL.md。

## 9. 仓库职责

- Zhanfg/Fusion-Control：RCL、Provider、Root Adapter、启动模块、WebUI、CLI、SDK、协议及配置。
- Zhanfg/OnePlus13-kernel：Fusion Kernel 控制工程，integration/fusion-v3-fullstack 分支；完整 OKI 构建、AK3、验收。
- ZhanfgBuild/android_kernel_common_oneplus_sm8750：common 源码与内核补丁。
- Zhanfg/PatchNest：KPM CLI、管理与 catalog。
- Zhanfg/KernelPatch-Public：核心依赖与 Runtime 研究。
- 不破坏现有稳定分支；每个功能独立 PR，记录上游 SHA、许可证、测试、回退条件。避免复制大规模源码进入本仓库。

## 10. 发布与验收

GitHub Actions 首选公开 CI；CircleCI 可作为完整编译备用。预检、宿主单测、实际 Kbuild、ABI/KMI、真机验证分别记录。没有构建产物或真机结果不得声称通过。发布等级：planned / implemented / host-tested / kernel-built / device-tested / stable。完整基线须使用 pinned full OKI manifest，不使用 stub 构建作为刷机产物。

最终交付：Fusion Kernel AK3（内核项目），Fusion Control 普通模块 ZIP，CLI/SDK、兼容 Runtime 与独立诊断工具（后四项尽可能随管理模块交付）。现阶段只交付文档与项目骨架，不提供可刷入包。

## 11. 禁止隐含决策

不自动修改 boot/init_boot/vendor_boot/vendor_dlkm，不关闭 SELinux、KCFI/BTI 或签名验证，不重复 SU，不假设内核支持任意 API，不声称闭源原创功能复刻，不默认全功能开启。遇到未知 KMI、签名、ABI、许可证或安全边界时停止对应操作并记录阻塞；保留正常系统运行路径。


## Charon 研发规范（2026-12-07）
以 [CHARON_PLAN.md](CHARON_PLAN.md) 为新增跨工程规划，[COMPATIBILITY.md](COMPATIBILITY.md) 为冲突及证据门禁，[BENCHMARKS.md](BENCHMARKS.md) 为验收；与历史规划冲突时采用更严格的安全/兼容约束。均为规划，真实进度见 STATUS.md；不改变现有 P0–P10 编号或版本。
