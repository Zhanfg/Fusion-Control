# 兼容性审计与门禁（CCG）
日期 2026-12-07；本文件不是已运行的 CI。机器清单位于 [OnePlus13-kernel/compatibility/conflicts.toml](https://github.com/Zhanfg/OnePlus13-kernel/blob/main/compatibility/conflicts.toml)。项目历史报告与公开文档证据分开，未固定源码的候选均待审计。
- HMBIRD / SCX：项目曾报告策略编号 7 冲突；上游 SCHED_EXT 及调度接管语义见 [Linux](https://docs.kernel.org/scheduler/sched-ext.html)。目标源码/厂商 UAPI 仍需逐项核对；分构建，不直接改编号。SCX 不调度 GPU/NPU。
- GKI：固定 config、结构及符号是 [KMI](https://source.android.com/docs/core/architecture/kernel/stable-kmi) 约束。历史 3048 个 ColorOS 16 符号样本：完整容器 1815、SYSVIPC 1811、cgroup 990、bridge netfilter 336、USER_NS/PID_NS 各 0；有重叠，非 ColorOS 17 验收。不得关闭 CRC 强载。Android cgroup 与容器的控制器归属要核查。
- Gunyah 默认 EL2 / Linux EL1 见 [Qualcomm](https://docs.qualcomm.com/bundle/publicresource/topics/80-70022-3/virtualization.html)；标准 KVM EL2 Host 不能默认可用。Gunyah KVM API RFC 仅实验。不得破坏原厂虚拟化、安全链。
- 内存：ZRAM/Writeback 参考，[ZSWAP](https://docs.kernel.org/admin-guide/mm/zswap.html) 作为独立方案；重复压缩、扫描、写回、THP/KSM/DAMON/MGLRU 的开销靠实测，不设未经证实硬互斥。
- Root 与文件部署：单授权栈、单活动 Zygisk Runtime；[KernelSU 元模块](https://kernelsu.org/guide/metamodule.html) 单实例；[OverlayFS](https://docs.kernel.org/filesystems/overlayfs.html) 禁止重叠 upper/work。SUSFS 与候选部署后端只测试正常语义、生命周期及资源，不优化隐蔽性或检测绕过。
- GPU：UMD/KMD/GMU firmware 不同层；应用级驱动选择，原厂回退；不要假设 Turnip 与厂商帧增强兼容。禁止未授权读取受保护缓冲区；数据格式、同步、DDR 带宽和拷贝必须实测。
- [ANVIL](https://arxiv.org/abs/2603.26835) 依赖视频解码运动信息；不能推导游戏超帧。GSR 2 时序输入需按实际版本验证；60→120 FPS 是实验目标而非保证。
- Power HAL、FAS、SCX、CPUFreq 统一控制权；同 policy 单 governor、同 queue 单 I/O scheduler、同 socket 单 TCP CC；编译共存不等于活动共存。
- NTSYNC 独立 backport 及用户态匹配；KPM/LKM 保留签名、硬化和生命周期检查。

## 门禁
来源/许可证/固定提交 → 配置依赖 → 独立 Kbuild → 完整 OKI → KMI/ABI → 授权与正常文件系统行为 → 设备实际负载 → 性能、功耗、温控 → 回退 → 发布。任何缺失证据标 unknown；不将编译当真机。调试构建使用 KASAN/KCSAN/Lockdep，发布不默认启用高开销诊断。阻塞规则需要明确映射到 Kconfig、runtime 或硬件前提；警告规则要求对照实测，不能一概禁止编译。
