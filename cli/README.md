# fusionctl: P1 read-only prototype

```sh
cargo run --locked -- status
cargo run --locked -- capabilities
cargo run --locked -- --config-stdin feature get vm.virtio_net < tests/fixtures/kernel.config
```

The CLI reads nothing automatically. The optional input is a caller-supplied,
plain-text kernel config (up to 1 MiB). It describes compiled availability in
that config, not a booted kernel. A missing symbol stays unknown; an explicit
`n` is unsupported in the supplied config; `y` or `m` never proves runtime
enablement. For this one-shot CLI, `request_id` is null. Commands other than
`status`, `capabilities` and `feature get ID` are not implemented. No Root, writes,
device probes, daemon or release artifact is involved.

`status` reports the CLI version and how many capabilities are registered.
It does not read stdin or probe the device and reports runtime state as
unknown. Use the config queries separately; `--config-stdin status` is rejected.

## 4K build evidence fixture

The minimal [fixture](../tests/fixtures/fusion-4k-image.config) uses the fifteen
verified settings (4K plus fourteen VM/container build requirements) from
[isolated candidate run 47707299417](https://github.com/Zhanfg/OnePlus13-kernel/actions/runs/47707299417).
The registry also keeps its existing KVM query, which remains unknown when
KVM is not in the input. No option, even when compiled in, implies actual
device enablement, vendor module compatibility or a successful guest boot.

## ZRAM and swap build evidence

`memory.swap`, `memory.zram`, `memory.zram_writeback`,
`memory.zram_multi_comp`, `memory.zram_lz4_default` and `memory.zswap`
inspect corresponding Kconfig flags from stdin. The
[memory fixture](../tests/fixtures/charon-118-memory-lz4.config) uses the six
settings from the Clang 18 control Image in
[run 48171865848](https://github.com/Zhanfg/OnePlus13-kernel/actions/runs/48171865848).
`memory.zram_lz4_default` checks the build's default selection; it does not
read the currently active compressor. Writeback support does not mean a
backing device is configured, and swap support does not mean swap is active.
No sysfs, procfs, privilege or mutation is used.

## TCP and queue build evidence

The six read-only `network.*` IDs inspect CUBIC, BBR, CAKE, FQ, FQ-CoDel and
PIE. [Stock 4K Debug](https://github.com/Zhanfg/OnePlus13-kernel/actions/runs/48087134821)
has CAKE explicitly off; the [opt-in CAKE Image](https://github.com/Zhanfg/OnePlus13-kernel/actions/runs/48217891769)
has it modular. In both, CUBIC, BBR, FQ and FQ-CoDel are built in; PIE is off.

```sh
cargo run --locked -- --config-stdin feature get network.qdisc_cake \
  < tests/fixtures/charon-118-network-cake.config
```

This checks the supplied build’s `CONFIG_NET_SCH_CAKE`, not whether its
module is present, loaded, compatible, or attached to a device interface.
BBR is not labeled v3. No active queue or TCP default is inferred.

## F2FS and TMPFS build evidence

The ten `storage.*` queries report F2FS, compression, its five codec
options, TMPFS, and TMPFS POSIX ACL / XATTR flags. The
[stock fixture](../tests/fixtures/charon-118-storage-stock.config)
and [ACL fixture](../tests/fixtures/charon-118-storage-acl.config) record
exact settings from [stock Debug](https://github.com/Zhanfg/OnePlus13-kernel/actions/runs/48087134821)
and the [opt-in lab](https://github.com/Zhanfg/OnePlus13-kernel/actions/runs/48277228741).

```sh
cargo run --locked -- --config-stdin feature get storage.tmpfs_xattr \
  < tests/fixtures/charon-118-storage-acl.config
```

This does not discover a mounted filesystem, file compression, an active
algorithm or applied ACLs. Each flag is examined independently; a missing
subfeature is not inferred from its parent flag.
