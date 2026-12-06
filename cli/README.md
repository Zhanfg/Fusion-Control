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
