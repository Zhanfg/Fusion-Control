# Project status

更新：2026-12-06

## 已有事实

- Fusion-Control 新建公开仓库；当前只建立规范、功能清单、协议草案、路线与来源记录。
- OnePlus13-kernel 存在 integration/fusion-v3-fullstack 分支及 config gate、目标配置片段和 preflight 工作流；已报告宿主预检通过，并非完整内核编译。
- KernelPatch-Public 的 refactor/dual-backend-runtime 已有 ABI v1、只读 native 握手及部分生命周期修复；native 当前 NOT_READY；LKM 完整移植未完成。
- PatchNest 已有统一仓库、catalog 设计及双后端只读探测分支。
- Nova 源码参考点：1439545f12bffe0263690ba862139b70ee5f20cf。在线 KPM 商店未核实。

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
