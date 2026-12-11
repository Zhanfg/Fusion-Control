# Charon Memory Preview 02 — Common and full OEM validation evidence

**Development evidence only. No boot package, flash authorization, ColorOS 17 ABI acceptance, or production-default change.** Default remains LZ4.

Cumulative source [5942ef2287e983137d97db5b575dea36ca5608f7](https://github.com/Zhanfg/Charon/commit/5942ef2287e983137d97db5b575dea36ca5608f7), tree `05076df625163c7f051673c676cee44b41b907c1`. The mutually exclusive profiles test the same source under different settings; this does not imply the features can or should be enabled together.

| Profile | Build | Verified evidence | Scope |
|---|---|---|---|
| Alias/Delta with immutable base pool | [48575489441](https://github.com/Zhanfg/OnePlus13-kernel/actions/runs/48575489441) | [16420667377](https://github.com/Zhanfg/OnePlus13-kernel/actions/runs/48575489441/artifacts/16420667377), SHA-256 `e40804b2dc457dae2f1c3e208f0a6e2bfda694d169b17b46a3bf9ee7332bff74` | ARM64 guests with independent byte-exact Alias/Delta, KUnit, single/dual-lane and negative controls. |
| M02 true Swap | [48579018223](https://github.com/Zhanfg/OnePlus13-kernel/actions/runs/48579018223) | [16422552025](https://github.com/Zhanfg/OnePlus13-kernel/actions/runs/48579018223/artifacts/16422552025), SHA-256 `402d8a5fc5c03e204e9bd383542f442bbc8f6603f93a966521cc5aaea66f0893` | Six guest captures; burst pressure, async/sync fallback, CPU1 transitions, true same-sector EIO retry and byte-exact reads. |
| ZMS plus diagnostic owner probe | [48582864924](https://github.com/Zhanfg/OnePlus13-kernel/actions/runs/48582864924) | [16425545330](https://github.com/Zhanfg/OnePlus13-kernel/actions/runs/48582864924/artifacts/16425545330), SHA-256 `fdfee159ae2e08143da208f46ecbb21bf9861bb0797e5edb62069d7317c45695` | KASAN/lockdep 2/8-vCPU encrypted RAM; four major data-path controls: exact packed readback, BIO EIO rollback, corruption rejection, final release. Owner instrumentation does not authorize cross-app sharing. |
| Common default-off ABI | [48589041643](https://github.com/Zhanfg/OnePlus13-kernel/actions/runs/48589041643) | [16426688497](https://github.com/Zhanfg/OnePlus13-kernel/actions/runs/48589041643/artifacts/16426688497), SHA-256 `7cbc87738833bb132015b6d53e9c1c0656553bcaf4d6c367ca5a14c72ab98be1` | Same Clang 18/LLD hashes and effective stock configuration as [Batch 03](https://github.com/Zhanfg/OnePlus13-kernel/actions/runs/48330427432/artifacts/16300417403), modular ZRAM with LZ4. No optional experimental codecs or fixtures. |

Default-off Common comparison is byte-identical for `Module.symvers` (16,926 rows, SHA-256 `00888f05aff216405adeb6ca9e3f1c5a20ea6f2bce5612d0fec01669b2979a29`) and `vmlinux.symvers` (16,405 rows, SHA-256 `003de9bcd612999294be0c3194f171c4cbd74dc0943aa5114bd211dd4ba27b11`). No zero CRC, additions, removals or changes in export metadata. Common inventories: 622 built-ins, 99 module-list entries, no additions or removals. Build control `537aa2571d468834d9273abb24c9611313d82fa6`. The archive contains configs and evidence; not a downloadable Image or AK3.

The prior DENSE issue was resolved by preserving the final size limit while providing a temporary worst-case encode buffer, and proving the genuine decoder rejection path in [48572100655](https://github.com/Zhanfg/OnePlus13-kernel/actions/runs/48572100655). No legacy CRC alteration or weakening of the decoder gate.

## Remaining release gates

1. The separate default-off OEM projection described below completed a full build and a paired flat-table check. Recover exact, independently selected 4K Common and MSM link tables and compare module/provider closure against the exact stock target. The earlier Common guest evidence is not a test of the projected OEM source.
2. Verify ABI/KMI, OEM module/provider load and measured hardware behavior on the intended PJZ110 ColorOS 17 baseline. No device test is being requested while these conditions remain open.
3. Keep Alias/Delta, ZMS and kcompressd experimental; resolve real ownership/isolation and test pressure, resource accounting, large realistic workloads, signal/shutdown and sustained power before production. LZ4KDS as a default comes last, not in Preview 01.

## Default-off OEM source projection

[Source `b8fbf979b7b128513c86a113959be440e10c33d3`](https://github.com/Zhanfg/Charon/commit/b8fbf979b7b128513c86a113959be440e10c33d3),
tree `5fb99fb51a4c9777356d9af8162995b38ef0153d`, branches from the
exact full-OEM .202 Preview 01 candidate `6f1ecdf646e9e19361ef399fe72b3c6805fea82d`.
It copies only the real Memory Preview 02 changes since tested Batch 03
(`ab4df8735cbb11cb72044bc48949f349ca04c8d1`), not the inherited
scheduler, storage, OEM-driver or other branch history.

Of 59 memory differences, 58 exact blobs (45 additions, 13 modifications)
had identical expected preimages/modes at the OEM parent and were staged
without source conflicts. The single overlapping file, `gki_defconfig`,
is intentionally identical to the OEM parent: the two experimental codec
module selections are not imported. This preserves the Preview 01
networking, native ZRAM and watermark configuration. No production branch
or package was changed. [Projection receipt](https://github.com/Zhanfg/Charon-Reference-Vault/blob/4e3e00ccf69dfb5b28f7643843d5d0808dc48a8e/analysis/pjz110-17.0.1.202/charon-memory-preview02-oem-default-off-source.json).

## Full default-off OEM build (offline output, not flashable)

[Run 48714790626](https://github.com/Zhanfg/OnePlus13-kernel/actions/runs/48714790626) completed using control `e92f3c9446e606bf7dc5a32e8d9542601838e6b7`. The [downloadable raw Image archive](https://github.com/Zhanfg/OnePlus13-kernel/actions/runs/48714790626/artifacts/16494577978) has ZIP SHA-256 `ce89d3f695d009987192f2970da0a3ee92a3b9e6576c838ae79013714795ba4b` and Image SHA-256 `1b526d71dae65b46dea6890a9aa2e80cabfed87fd236a3a1230955c08bfe42fb`. Verified actual embedded IKCONFIG and 4 KiB Image header; ordinary LZ4, CUBIC, module signature policy and SELinux are unchanged. Three added options are all disabled.

Independently compared the [compact evidence](https://github.com/Zhanfg/OnePlus13-kernel/actions/runs/48714790626/artifacts/16494159103) with exact OEM baseline 48677768400: flat `Module.symvers` identical byte-for-byte (11,667 nonzero CRCs), 487 identical module paths and identical boot indexes. Separate configured Common and MSM tables were not captured. Equal paths do not prove module byte equality or vendor/provider acceptance. The raw Image is not an AK3 or boot package; exact target KMI and device AVB remain unresolved. Do not flash and do not run phone tests from this artifact.
