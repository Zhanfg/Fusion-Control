# Upstreams and provenance

以下为研究入口；除明确记录的 commit 外，均须在移植前重新固定 revision、确认许可证及实际 API。链接不代表已移植或已验证。

| 项目 | 研究用途 |
|---|---|
| [OnePlus13-kernel](https://github.com/Zhanfg/OnePlus13-kernel/tree/integration/fusion-v3-fullstack) | Fusion Kernel 控制工程；已建立预检分支，尚无完整 V3 build |
| [common fork](https://github.com/ZhanfgBuild/android_kernel_common_oneplus_sm8750) | 源码候选；旧合并冲突不能视为完成 |
| [OnePlusOSS manifest](https://github.com/OnePlusOSS/kernel_manifest) | 完整 OKI 官方基线 |
| [OnePlusOSS modules/DT](https://github.com/OnePlusOSS/android_kernel_modules_and_devicetree_oneplus_sm8750) | 厂商模块、设备树与 KMI |
| [Hipuu](https://github.com/Hipuu/OnePlus13-KernelBuilder) / [WildKernels](https://github.com/WildKernels/kernel_patches) | 公开调度、网络、容器等补丁参考 |
| [Sakura build](https://github.com/yingchao6622/Oplus13-sakura-build) | 功能对照；私有源码不作为依赖 |
| SpiderDroid AK3 6.6.163 / KowSU Pro 35854 | 功能对照；闭源、无可复现源码证据；不在公开仓库存放原始用户附件 |
| [SukiSU Nova](https://github.com/SukiSU-Nova/SukiSU-Nova/tree/1439545f12bffe0263690ba862139b70ee5f20cf) | 2026-11-17 已查 main 快照，kernel/extension、kernel/feature、KPM Bridge v2；在线 KPM 商店未确认 |
| [PatchNest](https://github.com/Zhanfg/PatchNest) | KPM 管理端及 catalog |
| [KernelPatch-Public dual backend](https://github.com/Zhanfg/KernelPatch-Public/tree/refactor/dual-backend-runtime) | ABI v1、状态设备；native 当前 NOT_READY |
| [KernelPatch-Public EXP review](https://github.com/Zhanfg/KernelPatch-Public/tree/integration/exp-lkm-isolated-20261031) | LKM 研究尚阻塞；仅 argv 扩展等 |
| [PatchNest manager branch](https://github.com/Zhanfg/PatchNest/tree/feature/dual-backend-manager) | 只读后端探测 |
| [FolkPatch](https://github.com/LyraVoid/FolkPatch) | 独立 LKM Runtime 参考；目标 KMI 未验证 |
| [KPatch-Next](https://github.com/KernelSU-Next/KPatch-Next) | 传统后端 |
| [KPatch-Next EXP](https://github.com/741afb7/KPatch-Next-EXP) | LKM 研究 |
| [SukiSU-KPM-Module](https://github.com/youyao666/SukiSU-KPM-Module) | 公开动态加载案例，实际目标 6.6 未验证 |
| [sched-ext/scx](https://github.com/sched-ext/scx) | SCX 策略 |
| [memcomp RFC branch](https://github.com/nakixii/linux/tree/memcomp/android16-6.12) | 候选公开 6.12 实现；与 Sakura 的同源关系未确认，6.6 移植待研究 |

每次移植记录：origin URL, commit SHA, license, file list, patch hash, conflicts, test evidence。保留作者归属和许可证。不得将闭源原始二进制或未授权附件作为开源源码发布。


## 新增候选
见 [UPSTREAM_CANDIDATES.md](UPSTREAM_CANDIDATES.md)。未固定提交、未验收的候选不是已集成依赖。
