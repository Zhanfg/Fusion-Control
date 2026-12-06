# Project status

更新：2026-12-06

## 已有事实

- Fusion-Control 新建公开仓库；当前只建立规范、功能清单、协议草案、路线与来源记录。
- OnePlus13-kernel 存在 integration/fusion-v3-fullstack 分支及 config gate、目标配置片段和 preflight 工作流；已报告宿主预检通过，并非完整内核编译。
- KernelPatch-Public 的 refactor/dual-backend-runtime 已有 ABI v1、只读 native 握手及部分生命周期修复；native 当前 NOT_READY；LKM 完整移植未完成。
- PatchNest 已有统一仓库、catalog 设计及双后端只读探测分支。
- Nova 源码参考点：1439545f12bffe0263690ba862139b70ee5f20cf。在线 KPM 商店未核实。

## Fusion V3 内核 P1（2026-12-06）

- 官方 common 基线 e1b346b6b4f4096eb342ae3684838a942fd6f6c4，msm 6028f47faddaa27700f8dd3a1d83906ea8f27170，vendor d50b305f7da9e14715a25120a4ac7b1a4b8b97c3；仍是公开 6.6.118 OKI，不能视为 ColorOS 17 匹配。
- 独立源码分支 [fusion-v3/official-fullstack-p1](https://github.com/ZhanfgBuild/android_kernel_common_oneplus_sm8750/tree/fusion-v3/official-fullstack-p1)，提交 [98633fe](https://github.com/ZhanfgBuild/android_kernel_common_oneplus_sm8750/commit/98633fe94f0ebd763fb9eec61aae810a08b07f23)：真实 gki_defconfig 新增 13 项容器/VM 配置。保留官方 SCX/SLIM，不强行引入 HMBIRD/KPM。
- 构建工程 [6434786](https://github.com/Zhanfg/OnePlus13-kernel/commit/643478652017ffa58eacf822674dbe6526106ef4)：锁定源码、完整 35 项目 OKI 同步、基线与候选 sun perf 构建、最终 Image IKCONFIG 检验、失败证据留存。
- [完整构建 CI #47653879241](https://github.com/Zhanfg/OnePlus13-kernel/actions/runs/47653879241) 已提交，首次查询 queued；未确认成功，不发布刷机包。下一次读取真实 CI 日志，解决源码同步/构建/Kconfig/KMI 问题；然后再进行 NTSYNC backport、其他虚拟化功能和调度器独立候选。

## 尚未完成

RCL 代码、Root Adapters、Provider、CLI、WebUI、模块 ZIP、LKM Runtime、完整 V3 build、实际 KMI/CRC 检查、设备验证、许可证最终选择。

## 已知阻塞

1. 当前 ColorOS 17 精确固件及 vendor module ABI 未验证。
2. 官方 OKI 与旧自定义 common 的冲突未完成；HMBIRD 与 SCX 策略编号 7 冲突。
3. memcomp 与 ZRAM/zswap 的兼容关系；SDDC/ZMS 等闭源特性来源与等效性未验证。
4. KPM 后端的 KMI、模块签名、KCFI/BTI、生命周期及授权安全验证。
5. 各 Root 框架可用的公开管理接口不相同；未知能力不承诺实现。
6. Nova 全部功能的对齐为研究目标；保留真实硬件、安全状态、审计与现有授权机制。

## 下一次接手

先读 IMPLEMENTATION.md、FEATURES.md、PROTOCOL.md、ROADMAP.md、UPSTREAMS.md。建立 P1 只读能力注册、schema 验证与测试，并同步核对 P0 内核基线。任何状态变化更新本文，附 commit、CI 链接及测试级别。不从聊天记忆补造已完成事项。
