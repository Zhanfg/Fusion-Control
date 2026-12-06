# Fusion Control

Root-independent Android kernel capability compatibility layer (RCL).

Fusion Control aims to provide a single ordinary Root module with offline WebUI, CLI and SDK. Existing Root frameworks retain authority over permission grants; supported kernel features are discovered and managed through independent providers.

**Status: documentation and repository bootstrap; no flashable module or runtime release.**

## Read first

| Document | Purpose |
|---|---|
| [IMPLEMENTATION.md](IMPLEMENTATION.md) | Normative project requirements and architecture |
| [FEATURES.md](FEATURES.md) | Full target feature inventory and acceptance |
| [PROTOCOL.md](PROTOCOL.md) | Draft unified control protocol |
| [ROADMAP.md](ROADMAP.md) | Staged implementation plan |
| [UPSTREAMS.md](UPSTREAMS.md) | Reference projects and provenance |
| [STATUS.md](STATUS.md) | Actual progress, blockers and next steps |
| [AGENTS.md](AGENTS.md) | Persistent development instructions |

## Planned layout

```
core/          # capability registry and transaction policy
adapters/      # authorized Root framework interfaces
providers/     # independent kernel capability interfaces
cli/           # command-line client
module/        # boot integration and module packaging
webui/         # offline management interface
sdk/           # third-party client contract
schemas/       # versioned protocol and configuration
tests/         # host and device test fixtures
```

Related: [Fusion Kernel kernel](https://github.com/Zhanfg/OnePlus13-kernel/tree/integration/fusion-v3-fullstack), [PatchNest](https://github.com/Zhanfg/PatchNest), [KernelPatch-Public](https://github.com/Zhanfg/KernelPatch-Public).

Public repository; final license selection and component-specific license notices are pending before distributing implementation code.

Current version: **0.1.0-dev**. See [VERSIONING.md](VERSIONING.md).
