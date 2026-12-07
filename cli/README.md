# fusionctl: P1 read-only prototype

```sh
cargo run --locked -- capabilities
cargo run --locked -- --config-stdin feature get vm.virtio_net < tests/fixtures/kernel.config
```

The CLI reads nothing automatically. The optional input is a caller-supplied,
plain-text kernel config (up to 1 MiB). It describes compiled availability in
that config, not a booted kernel. A missing symbol stays unknown; an explicit
`n` is unsupported in the supplied config; `y` or `m` never proves runtime
enablement. For this one-shot CLI, `request_id` is null. Commands other than
`capabilities` and `feature get ID` are not implemented. No Root, writes,
device probes, daemon or release artifact is involved.

## 4K build evidence fixture

The minimal [fixture](../tests/fixtures/fusion-4k-image.config) uses the fifteen
verified settings (4K plus fourteen VM/container build requirements) from
[isolated candidate run 47707299417](https://github.com/Zhanfg/OnePlus13-kernel/actions/runs/47707299417).
The registry also keeps its existing KVM query, which remains unknown when
KVM is not in the input. No option, even when compiled in, implies actual
device enablement, vendor module compatibility or a successful guest boot.
