# Project status

## 0.1.0-dev aggregate symbol evidence and offline import audit (2026-12-06 23:05 UTC)

- [Candidate run 47707299417](https://github.com/Zhanfg/OnePlus13-kernel/actions/runs/47707299417) passed at `085ace3de4b5dea31a08a1aea090faf22444c3bb` with unchanged source `adad4e7d3bce77c14b020de66e91b005c4ee0055`. Verified [archive 16011394379](https://github.com/Zhanfg/OnePlus13-kernel/actions/runs/47707299417/artifacts/16011394379) SHA-256 `35017b44ea19b5707fe7a3e2a457627ef6cbc47e501f2fd19e3a103a05acd4df`, Image IKCONFIG (4K + 14 required values) and aggregate `Module.symvers` SHA-256 `f8e0deaad0712aafc12afabf77725fee9b1236c9d3fbbbd1970baa1c86451a66`. It has 9,726 unique exports, no zero CRCs, and identical built-in records to the first candidate's `vmlinux.symvers`. The rerun's CI-reported Image digest is `bef9a9f398e14b0739ed356a9c2e101c3200e37ceaee6d3c849ca5a1b5d07796`, different from the earlier Image; bit-for-bit reproducibility is not established.
- Presence-only versus the pinned public Qualcomm and OnePlus declaration files: **3,052/3,052 distinct symbols** present, including seven rfkill and two ARC4 exports from loadable candidate modules (not vmlinux). List blobs `506317f7c77ca233b68c06916b19430b8f3f87fd` and `63af968790ce4913be329d169f3a383b0ffd6afe`. A comparator self-check on the real table passed, but is not a cross-build comparison. [Paired official symbol run 47701185372](https://github.com/Zhanfg/OnePlus13-kernel/actions/runs/47701185372) remains in the build step and has not delivered its table.
- [Control PR #30](https://github.com/Zhanfg/OnePlus13-kernel/pull/30) at `74e6a911aa561a1efa1519081e6a8853050b85d6` merged at `de64b09a2a25b35f5df4bf08e686451087851033`. Added a read-only audit of saved kmod import CRC dumps versus candidate exports, with explicit per-module differences and summary digests. 13/13 local fixtures and [same-head preflight 47713806391](https://github.com/Zhanfg/OnePlus13-kernel/actions/runs/47713806391) passed. No module was loaded or device read.
- Next: verify and compare the older official fixture CRCs when available; use actual versioned import dumps from the exact ColorOS 17 firmware separately. Published-list presence, export CRC metadata, complete Android KMI, and device acceptance remain distinct. No source-candidate merge, release or flash.

## 0.1.0-dev isolated Fusion 4K Image and config verified (2026-12-06 22:04 UTC)

- [Isolated candidate run 47700540541](https://github.com/Zhanfg/OnePlus13-kernel/actions/runs/47700540541) passed on control `6d72701ce77fe4d9a5127d4f1e5d27f961fb826d` and source `adad4e7d3bce77c14b020de66e91b005c4ee0055`; the ADIOS declaration worked without relaxing Kleaf checks. Verified [artifact 16009773095](https://github.com/Zhanfg/OnePlus13-kernel/actions/runs/47700540541/artifacts/16009773095) SHA-256 `5e32fda533a9ccb04d47ba3636641dd0673d7e8fe1baa6fa483c04ebe3cc9373`. The extracted Image config matches 4K and all 14 requested values, with ADIOS modular and MODVERSIONS enabled. CI-reported Image hash: `f6c9593d15ebecb952834d899936ccd914148824e9c58ef1f24e0a20caa8f8b2`. The archive does not contain Image bytes or a flashable package.
- Candidate `vmlinux.symvers` SHA-256 `9074b9b9100005571c8fbc89005b03cd83878ae7123e3caa070c66ec0ae321b5` verified; all 9,364 unique records are owned by vmlinux and have nonzero CRCs. Presence-only against pinned public lists finds 602/602 official OnePlus entries and 2,471/2,480 Qualcomm entries. The nine absent from vmlinux are ARC4 and rfkill families; both are configured as modules, so the result does not establish missing exports in the aggregate table. This is not an audit against genuine ColorOS 17 imports.
- Real cquery output declared `kernel_aarch64_Module.symvers` alongside `vmlinux.symvers`; the first collector retained only the latter. [Control PR #27](https://github.com/Zhanfg/OnePlus13-kernel/pull/27) at `085ace3de4b5dea31a08a1aea090faf22444c3bb` now captures the known qualified aggregate with original-name evidence and fails on ambiguity. Local 18/18 and [same-head preflight 47707291685](https://github.com/Zhanfg/OnePlus13-kernel/actions/runs/47707291685) passed. [Candidate evidence rerun 47707299417](https://github.com/Zhanfg/OnePlus13-kernel/actions/runs/47707299417) dispatched; [official source fixture 47701185372](https://github.com/Zhanfg/OnePlus13-kernel/actions/runs/47701185372) is still building. Source pin unchanged.
- Next: compare both aggregate symbol tables using the official declared lists as source-based diagnostics, then obtain actual ColorOS 17 vendor module import/CRC evidence before KMI acceptance. Mixed OEM source integration, device checks and release remain open.

## 0.1.0-dev exported-symbol comparison tooling (2026-12-06 21:04 UTC)

- [Control PR #29](https://github.com/Zhanfg/OnePlus13-kernel/pull/29) at `1282df3ae59e8bddca98834142f7ce2b2163bf93` merged into main at `650b0d6d6a6f04b4985e550945bc03c7e7d3a184`. `scripts/compare-kmi-symbols.py` compares CRC, owning module, export type and namespace for an explicitly supplied set of required exports. Missing or zero-CRC records fail the comparison; duplicate or malformed input is rejected. The report hashes all three inputs and never claims KMI validation. Local 10/10 host tests and [PR CI 47701213495](https://github.com/Zhanfg/OnePlus13-kernel/actions/runs/47701213495) passed; fixture tests only.
- [Isolated candidate 47700540541](https://github.com/Zhanfg/OnePlus13-kernel/actions/runs/47700540541) remains in compilation. Verified [sync evidence 16009178186](https://github.com/Zhanfg/OnePlus13-kernel/actions/runs/47700540541/artifacts/16009178186) SHA-256 `fff7dfa8c1c604647174f5b7d1cb9da958fa5a13ed5759c990dc6d3a6f6f29a9` and all 35 projects on exact control `6d72701ce77fe4d9a5127d4f1e5d27f961fb826d`; [same-head preflight 47700534265](https://github.com/Zhanfg/OnePlus13-kernel/actions/runs/47700534265) passed. No post-fix Image result yet.
- [Official fixture symbol-evidence run 47701185372](https://github.com/Zhanfg/OnePlus13-kernel/actions/runs/47701185372) is in progress on the same control commit, with its official-source profile and text evidence collector. Prior official build proved 4K but did not retain `Module.symvers` contents; this run is to capture the older source fixture, not to substitute for the ColorOS 17 firmware/module requirements. Next: verify both archives and obtain an independently sourced, target-specific required import list before real device KMI assessment. No release or flash.

## 0.1.0-dev declare the built ADIOS module (2026-12-06 20:55 UTC)

- [Isolated 4K run 47695032182](https://github.com/Zhanfg/OnePlus13-kernel/actions/runs/47695032182) on `c6e30e54d936f9de18e7fa4dcc0f66b11982e41f` reached Kleaf output validation and failed on the sole undeclared module, `block/adios.ko`. Verified [artifact 16007935167](https://github.com/Zhanfg/OnePlus13-kernel/actions/runs/47695032182/artifacts/16007935167) SHA-256 `1ff65ec5e3db2ee71bc7cd187ea651bdcdf0ed07bb80ea12d52daeaae506b7e0`; no delivered Image or final IKCONFIG. Pinned Kconfig defaults ADIOS to modular and Kbuild maps the option to `block/adios.o`.
- [Fusion-Kernel draft PR #1](https://github.com/Zhanfg/Fusion-Kernel/pull/1) at `adad4e7d3bce77c14b020de66e91b005c4ee0055` declares that exact path through the vendor macro's `module_implicit_outs` on the 4K common target only. Defconfig, 16K targets, ABI lists and protections are unchanged. Independent local patch replay matched blob `05e23760118dfb2f8396c0bd1c8e35a9e5df1def`.
- [Control draft PR #27](https://github.com/Zhanfg/OnePlus13-kernel/pull/27) at `6d72701ce77fe4d9a5127d4f1e5d27f961fb826d` pins that candidate. Local 16/16 passed. [Isolated rerun 47700540541](https://github.com/Zhanfg/OnePlus13-kernel/actions/runs/47700540541) was dispatched at the exact head; verify 4K and all 14 requested features from Image IKCONFIG. Mixed OEM compatibility, ABI/KMI and real-device checks remain open.

## 0.1.0-dev official 4K build confirmed; Fusion common isolated (2026-12-06 20:04 UTC)

- [Official paired-source OEM control 47683155581](https://github.com/Zhanfg/OnePlus13-kernel/actions/runs/47683155581) on `dee2c06a44c19af6bf0b7523e64f6273248d3bd1` completed successfully. [Evidence 16005594383](https://github.com/Zhanfg/OnePlus13-kernel/actions/runs/47683155581/artifacts/16005594383) archive SHA-256 `6e0c30d47600c3795a807e27cecfc97ed90a868320dd954f974589dc6b667f43` independently verified; the 35 pins replayed. The vendor's explicit `sun-perf/dist/Image` was built (CI-reported SHA-256 `963d8f28bf962486fac86dbafc7e6f415831eee98c3dee89e75feb81afb33c52`) and its extracted IKCONFIG confirms `CONFIG_ARM64_4K_PAGES=y` and `CONFIG_MODVERSIONS=y`. None of the 14 Fusion feature requirements appear as the required `=y` values in the official result. The artifact contains only the Image digest and module file paths, not Image bytes or symbol CRCs. The OEM wrapper does not run its ABI check in this workflow, so build success is not an ABI/KMI result or ColorOS 17 device validation.
- This verifies the matching public OEM fixture under the current runner. The mixed candidate failure is not reproduced on that fixture. No changes to the Fusion source pin or ABI gates.
- [OEM draft PR #27](https://github.com/Zhanfg/OnePlus13-kernel/pull/27) at `c6e30e54d936f9de18e7fa4dcc0f66b11982e41f` adds an independent `candidate-common` mode. It uses the same 35-project candidate manifest, builds only `//common:kernel_aarch64` with Kleaf and no OEM header overlay, verifies the same 4K plus 14-feature requirements if an Image is produced, and retains declared text symbol evidence if available. Future OEM builds retain the paired 4K dist's text symbol/load inventory when present; no binaries are published. Local 16/16 and [same-head preflight 47695024560](https://github.com/Zhanfg/OnePlus13-kernel/actions/runs/47695024560) passed. [Isolated run 47695032182](https://github.com/Zhanfg/OnePlus13-kernel/actions/runs/47695032182) is in progress.
- Next: inspect the isolated candidate build and compare its evidence with an official 4K symbol baseline. Until a valid paired candidate and target-device checks exist, no merge of source candidates, flash or release.

## 0.1.0-dev P1 CLI contract and OEM sync evidence (2026-12-06 19:04 UTC)

- [Fusion-Control PR #2](https://github.com/Zhanfg/Fusion-Control/pull/2) at `da93a3dc56007cfa1da17bff20391c5524b5e880` merged into main at `bd1cc87303bdadd93d5f4fbab3c04317bd348491`. The Draft 2020-12 JSON Schema covers the two config-only commands, with CI validating actual CLI success/error output and rejecting envelopes that mix those branches or claim runtime evidence. Local Rust 1.85.1 format, Clippy, 7 Rust and 4 schema test groups passed; [host PR CI](https://github.com/Zhanfg/Fusion-Control/actions/runs/47688971387) and [docs PR CI](https://github.com/Zhanfg/Fusion-Control/actions/runs/47688971424) passed. No runtime probes, Root behavior, or release change.
- [Official OEM control 47683155581](https://github.com/Zhanfg/OnePlus13-kernel/actions/runs/47683155581) remains in the build step. [Sync evidence](https://github.com/Zhanfg/OnePlus13-kernel/actions/runs/47683155581/artifacts/16001697267) SHA-256 `e4e47b36cbf7c76dc727c3647ada35df76f33aec9eca1305e316565d2db26ae6` matched; profile marker is `official-control`, control pin is `dee2c06a44c19af6bf0b7523e64f6273248d3bd1`, and all 35 resolved pins independently verify. Build Image, ABI/KMI and device checks are not established.
- The [pinned palazik build workflow](https://github.com/palazik/actions_oplus_sm8750/blob/b48942287fc4408d4d7c66b78ba8d1c1746ae9f7/.github/workflows/Build%20Kernel.yml) builds the 6.6.144 common checkout via Kbuild, not via source pairing with this OEM msm checkout. Its published build method is not evidence that the mixed OEM build is compatible. Use it only as provenance; do not inherit ABI-protection removals. Next check the official control build result and identify a safe common-only compile or pair-wise audit without changing the current candidate.

## 0.1.0-dev official paired-source control (2026-12-06 18:00 UTC)

- [OEM run 47676326793](https://github.com/Zhanfg/OnePlus13-kernel/actions/runs/47676326793) with the exact sorttable wrapper blob `2aefe15f1ff1ebb2ef0b1145aedb0c6ed34ead54` retained the vendor header and proceeded to 4K `sun_perf` C compilation. It failed with multiple mixed-tree API mismatches: vendor declares `sched_cgroup_fork` returning `int` while candidate common declares `void`; vendor and common also disagree on `snapshot_write_finalize` and DMA sync declarations. Verified [artifact 15999641073](https://github.com/Zhanfg/OnePlus13-kernel/actions/runs/47676326793/artifacts/15999641073), SHA-256 `1e6271002a03bffa945d840bcd02b4c3d7a1b686c618bb9cfd5e4411374122e9`. No Image or KMI result.
- The official common `e1b346b6b4f4096eb342ae3684838a942fd6f6c4`, pinned msm `6028f47faddaa27700f8dd3a1d83906ea8f27170`, and modules/DTS `d50b305f7da9e14715a25120a4ac7b1a4b8b97c3` all advertise the same OnePlus firmware `PJZ110_16.0.9.401(CN01)` in their publication commits. The paired official common has the same task, power and DMA declaration blobs as this vendor tree. This is evidence for an isolated control, not a change to the 6.6.144-derived Fusion candidate.
- [OEM draft PR #27](https://github.com/Zhanfg/OnePlus13-kernel/pull/27) head `dee2c06a44c19af6bf0b7523e64f6273248d3bd1` adds an explicit `official-control` workflow mode. Only the common project changes; the other 34 manifest pins, runner setup and OEM targets stay fixed. The official path uses its unmodified wrapper and requires a 4K Image IKCONFIG; the default candidate retains all existing feature checks. 14/14 host checks and [same-head PR preflight 47683144360](https://github.com/Zhanfg/OnePlus13-kernel/actions/runs/47683144360) passed. [Official control run 47683155581](https://github.com/Zhanfg/OnePlus13-kernel/actions/runs/47683155581) is in progress.
- Next: compare the control result to the mixed build before changing any cross-tree interface, investigate compatible vendor source provenance, then compare ABI/KMI when artifacts exist. The official source is an older firmware comparison, not ColorOS 17 device acceptance. No release, flash or source merge.

## 0.1.0-dev OEM sorttable header overlay (2026-12-06 17:00 UTC)

- [OEM run 47670891390](https://github.com/Zhanfg/OnePlus13-kernel/actions/runs/47670891390) at control `2f6823419ecbe0cb9636ceba04bd5b64e39cfe41` passed the 35-project pin gate and progressed beyond the prior savedefconfig failure. It stopped at `sun16k_perf_modules_prepare` because the OEM overlay replaced `msm-kernel/scripts/sorttable.h` with a dangling symlink. The pinned vendor C source still includes the header, while the paired common source has integrated the template into its C file. Verified [artifact 15996633826](https://github.com/Zhanfg/OnePlus13-kernel/actions/runs/47670891390/artifacts/15996633826), SHA-256 `6d5021ee44630d52694de53446a8ac63f3a011607f77de95a1fd6ac00e223159`. No Image or final config produced.
- [OEM draft PR #27](https://github.com/Zhanfg/OnePlus13-kernel/pull/27) at `eccc98fe678eee60001153842ef4630760b3e903` applies a narrow, exact-blob-checked build-wrapper patch that retains only the paired OEM header when the common tree lacks it. No source pin, build target or verification gate changed. Exact pinned wrapper replay passed 4/4 focused host cases (correct fallback, normal overlay, missing vendor header, vendor symlink rejection); existing host suite 13/13 and [PR preflight 47676318090](https://github.com/Zhanfg/OnePlus13-kernel/actions/runs/47676318090) passed.
- [New OEM run 47676326793](https://github.com/Zhanfg/OnePlus13-kernel/actions/runs/47676326793) started on that exact control SHA. Next: check the build-wrapper blob and target logs, then verify the 4K Image IKCONFIG and collect ABI/KMI inputs if produced. ABI/KMI, device acceptance and release remain unverified; do not flash.

## 0.1.0-dev OEM Kleaf configuration remediation (2026-12-06 16:06 UTC)

- [OEM run 47664789859](https://github.com/Zhanfg/OnePlus13-kernel/actions/runs/47664789859) on `934ab92ca7c64459ff9e5ae29465ad48fcaf8ca3` passed the 35-project pinned sync gate. The OEM wrapper builds both sun perf targets; Kleaf rejected the noncanonical GKI defconfig at `kernel_aarch64_16k_config` before an Image was produced. Verified [build evidence](https://github.com/Zhanfg/OnePlus13-kernel/actions/runs/47664789859/artifacts/15994710946) SHA-256 `d896d489da8bdd031240c96e4057baedfd36ac395e0cc3404d0a91fb5a508748`. This was neither an Image build nor a KMI/device result.
- [Fusion-Kernel draft PR #1](https://github.com/Zhanfg/Fusion-Kernel/pull/1) at `a7d1856aea470876f0d6d2262c58279fc055e39f` replays the CI-generated savedefconfig delta with zero fuzz; it groups options in Kconfig order and removes redundant explicit PID_NS and IPC_NS defaults. The local generated blob matched the GitHub blob. The candidate branch and original source main were not merged.
- [Control draft PR #27](https://github.com/Zhanfg/OnePlus13-kernel/pull/27) head `2f6823419ecbe0cb9636ceba04bd5b64e39cfe41` pins the new candidate and requires `CONFIG_ARM64_4K_PAGES=y` from the final Image while keeping all 14 existing feature checks, including both namespace options. Local preflight 13/13 and [PR CI 47670831332](https://github.com/Zhanfg/OnePlus13-kernel/actions/runs/47670831332) passed. [New OEM run 47670891390](https://github.com/Zhanfg/OnePlus13-kernel/actions/runs/47670891390) was in progress on that exact head. Kleaf verification was not bypassed.
- [Opt-in LTS trial 47664148816](https://github.com/Zhanfg/OnePlus13-kernel/actions/runs/47664148816) still reports one ICE conflict and rejects its candidate with `Unexpected resolved blob`; evidence SHA-256 `e12d5697cfd7ad7823276ec991a08d8d741e3965ee006ac3b6f89b8b4ced7308` matched. No LTS resolution accepted or merged. Review the discrepancy separately; do not relax the exact hash gate.
- Next: verify the new OEM run's config actions, then 4K Image IKCONFIG and ABI/KMI inputs if produced. No version bump, release, or device claim.

## 0.1.0-dev P1 read-only CLI and OEM manifest gate (2026-12-06)

- [Fusion-Control PR #1](https://github.com/Zhanfg/Fusion-Control/pull/1) head `f651be1fd7ef20822bbebec45fbd4861d1699476` merged into main at `8f947dff86eb00c80fb6fb1e1d92fe3ae8d2416b`. Rust registry and `fusionctl capabilities` / `feature get ID` inspect only explicit Kconfig evidence for four initial entries. No input means unknown; compiled availability does not imply runtime enablement. Local Rust 1.85.1 format, Clippy and 7/7 host tests passed; [PR host CI](https://github.com/Zhanfg/Fusion-Control/actions/runs/47664606289) and [main host CI](https://github.com/Zhanfg/Fusion-Control/actions/runs/47664665651) passed. No authorization adapter, live device probe, Android compatibility or release claim.
- [OEM run 47663959629](https://github.com/Zhanfg/OnePlus13-kernel/actions/runs/47663959629) at `7db02dda641a529769146356d9a042b556a4d267` synced successfully, then failed the comparison before compiling. Verified evidence ZIP SHA-256 `805c0f14b47999070ebdd8d6579069500393b8420130a248006b86ef9a32e552`: all 35 project revisions match; Repo prints the workspace root as `.` rather than pinned `./`. No Image or KMI evidence.
- [OnePlus13-kernel draft PR #27](https://github.com/Zhanfg/OnePlus13-kernel/pull/27) updated at `934ab92ca7c64459ff9e5ae29465ad48fcaf8ca3` to accept only that root-path spelling difference, still rejecting wrong SHAs, other path changes and duplicate identities. The real resolved artifact passes locally; host tests 13/13 and [PR preflight](https://github.com/Zhanfg/OnePlus13-kernel/actions/runs/47664748505) passed. [Fresh OEM candidate](https://github.com/Zhanfg/OnePlus13-kernel/actions/runs/47664789859) on that SHA is in progress. No version bump, source pin change, merge of the OEM draft, or flashable release.
- Next: inspect the new OEM build and LTS trial evidence, verify Image IKCONFIG and collect ABI/KMI comparison inputs. For P1, expand only read-only evidence and maintain the config/runtime distinction.

## 0.1.0-dev CI remediation (2026-12-06)

- Original complete OEM run 47656350882 failed with runner ENOSPC; no build artifact, no verified final config or KMI. [Draft PR #27](https://github.com/Zhanfg/OnePlus13-kernel/pull/27) @ 7db02dda641a529769146356d9a042b556a4d267 splits sync/build evidence, uses depth-1 sync, limits fetch concurrency, expands runner cleanup, and reserves 6 GiB via a disk guard. Host tests 9/9; [preflight 47663959885](https://github.com/Zhanfg/OnePlus13-kernel/actions/runs/47663959885) success; [full OEM rerun 47663959629](https://github.com/Zhanfg/OnePlus13-kernel/actions/runs/47663959629) in progress at inspection. Remaining: verify sync, build, IKCONFIG and KMI; shallow history and space sufficiency are not yet proven.
- Original LTS audit conflict reproduced from independently verified stage blobs. [Draft PR #28](https://github.com/Zhanfg/OnePlus13-kernel/pull/28) @ 6e1905696cf43e8790b254ee99f776216de3e7fa adds an explicit, opt-in trial of the ICE single-hunk resolution with exact stage and output blob checks. Local 7/7 existing host tests; [preflight 47664150304](https://github.com/Zhanfg/OnePlus13-kernel/actions/runs/47664150304) success; [trial 47664148816](https://github.com/Zhanfg/OnePlus13-kernel/actions/runs/47664148816) in progress at inspection. Original failure evidence retained; no source merge. Historical OEM omission of IPv6 Jumbo helper and build/runtime compatibility require further review.
- No version bump, source pin change, release, flash or merge. Both PRs remain drafts. Next inspect actual new run evidence and only proceed on verified results.

## 0.1.0-dev continuity — immutable OEM build inputs (2026-12-06)

- [LTS audit #47656348007](https://github.com/Zhanfg/OnePlus13-kernel/actions/runs/47656348007) completed with `apply_exit=1`, `conflict_files=1`. The [evidence archive](https://github.com/Zhanfg/OnePlus13-kernel/actions/runs/47656348007/artifacts/15990767429) matched its published SHA-256. The only recorded conflict is `drivers/net/ethernet/intel/ice/ice_txrx.c`; independently verified the three index-stage blob IDs and reproduced the single conflict locally with `git merge-file --diff3`. This is a trial application against the OEM candidate, not an LTS merge. No side was chosen automatically.
- [OnePlus13-kernel PR #26](https://github.com/Zhanfg/OnePlus13-kernel/pull/26) head `614ed2ee1c0cd48377222af6256fe5501803996b` merged into control main at `e2a87656daeb6706d0041b54bdf97ea1851fc481`. Android Repo now initializes the manifest at the build-control checkout SHA, verifies its commit and XML before and after sync, and records `control.sha` in evidence. No project revision, version, or release gate changed. Host preflight: 7/7 locally and [PR CI #47657693069](https://github.com/Zhanfg/OnePlus13-kernel/actions/runs/47657693069), including manifest drift and XML mismatch fixtures. These tests do not perform full OEM sync/build.
- `feature/container-vm-foundation` in Fusion-Kernel remains one commit ahead of source main at `d5185700cdb8b82ca43f3609ebea46e029940e3d`; the 35-project pinned manifest uses that exact source SHA. [Full OEM build #47656350882](https://github.com/Zhanfg/OnePlus13-kernel/actions/runs/47656350882) was still running on the original control SHA `eb850bd07c784c48264480e6a67b58176d8e064b` at handoff, with no artifact available. It is not a validation run of the new control commit. No IKCONFIG, KMI, device boot, or flashable release evidence yet. Existing monitor retained; no duplicate run or monitor.
- Next: inspect full OEM build evidence and compare target ColorOS 17 module ABI/KMI. Review the Intel ICE conflict separately against the pinned OEM/ACK history and validate any resolution as an independent candidate before merging ACK changes.

## 0.1.0-dev first implementation (2026-12-06)

- Active source [Fusion-Kernel](https://github.com/Zhanfg/Fusion-Kernel/tree/main) retains OEM-derived 6.6.144 baseline 7c4d3772. Actual feature branch [feature/container-vm-foundation](https://github.com/Zhanfg/Fusion-Kernel/tree/feature/container-vm-foundation) @ d5185700cdb8b82ca43f3609ebea46e029940e3d updates gki_defconfig with 14 container/VM options. Source Kconfig inspected; final resolved values, KMI, runtime unknown. Preserve HMBIRD and platform hardening; no automatic flashing.
- Control main @ eb850bd07c784c48264480e6a67b58176d8e064b: freshly retrieved official OnePlus manifest f8e50677, all 35 projects pinned, replace common only with above candidate. Complete sun perf build and final Image IKCONFIG verification. Previous audit #47655117330 failed before patch application with Git shallow file changed; new audit isolates each shallow fetch in separate bare repository with alternates. No conflict resolution or LTS merge claimed.
- [Control preflight #47656338764](https://github.com/Zhanfg/OnePlus13-kernel/actions/runs/47656338764) success; [revised LTS audit #47656348007](https://github.com/Zhanfg/OnePlus13-kernel/actions/runs/47656348007) and [complete OEM candidate build #47656350882](https://github.com/Zhanfg/OnePlus13-kernel/actions/runs/47656350882) first queried in progress. No flashable release.
- Next inspect actual CI evidence, resolve LTS/vendor changes per subsystem; port NTSYNC independently after checking upstream ABI/dependencies. Project version stays 0.1.0-dev.

## Current project version (2026-12-06)

Fusion Kernel and Fusion Control independently start at 0.1.0-dev. The previous Fusion V3 label is historical, not a released version. The source fork is now [Fusion-Kernel](https://github.com/Zhanfg/Fusion-Kernel/tree/main); active build control remains OnePlus13-kernel/main. Historical release tags are unchanged. No release has been created. See VERSIONING.md.


更新：2026-12-06

## Branch consolidation (2026-12-06)

- Active control plane moved to [OnePlus13-kernel main](https://github.com/Zhanfg/OnePlus13-kernel/tree/main) @ d633b0750a8bd19ee65bdc8de5cd3367d9e9c6da via fast-forward. Original main retained at archive/legacy-main-20261206; historic files not active build inputs. See [BRANCHES.md](https://github.com/Zhanfg/OnePlus13-kernel/blob/main/BRANCHES.md) for inventory.
- Removed only two exact duplicate aliases tmp-ignore and ci/accelerate-pjz110-oki; their identical target refs remain. Open PRs, release branches and incompatible/unfinished source branches retained.
- [Fusion-V3-Kernel main](https://github.com/Zhanfg/Fusion-Kernel/tree/main) is now default, same pinned 7c4d3772a8db0a7ba1f010ffe87fa9e5cfbd237b as candidate; no unreviewed LTS changes merged. Legacy common fork unchanged.
- Fresh preflight tests (source pins, shell syntax, negative patch conflict) passed locally and [CI #47655512457](https://github.com/Zhanfg/OnePlus13-kernel/actions/runs/47655512457) success. Full delta audit #47655117330 is separate, not a build result.
- Future development starts from current main refs, small review branches only as necessary. Do not reuse old source/patch/config/binaries.

## OEM 候选开发已启动（2026-12-06）

- 新公开源码 fork [Zhanfg/Fusion-Kernel](https://github.com/Zhanfg/Fusion-Kernel/tree/fusion-v3/oem-6.6.144-candidate)，从 palazik 固定提交 7c4d3772a8db0a7ba1f010ffe87fa9e5cfbd237b 建立独立候选分支；没有继承旧自研源码。
- 新控制分支 [integration/fusion-v3-oem-refresh](https://github.com/Zhanfg/OnePlus13-kernel/tree/integration/fusion-v3-oem-refresh) @ d6719ccb3a778947b506102160390aa60917ba59，固定 OEM、ACK LTS 新旧提交；CI 执行源码差异统计、三方 patch 试应用与冲突留档，不自动提交。
- [审计 CI #47655117330](https://github.com/Zhanfg/OnePlus13-kernel/actions/runs/47655117330) 首次查询 in_progress。尚未合并源码、完成编译或真机验证。
- 官方缺失四提交包括 ABI、F2FS、UFS、CFI 与厂商 hooks；最新 OEM 同步提交本身变动 79062 行，须拆解审查，禁止整体盲目 cherry-pick。
- 6.12.23 @ d9053b90 来自 CPH2745/2747/2749 与 PLK110 官方源码；6.12.90 @ 8dd99e80 明确将所有冲突选为 Google 侧，保留 6.6.142 仅作祖先。两次 6.12.23 测试 CI 成功（29354511678、29355221684），未取得可验证产物或 PJZ110 启动证据。研究 NTSYNC、SCX/EEVDF、ZRAM ioctl/压缩后端、Gunyah/pKVM；优先独立 backport，不直接更换大版本 KMI。
- 下次先看 CI 冲突输出，核对厂商差异与 Google 增量；建立完整 OKI 候选编译。纯 ACK CI 仅参考。

## 最新基线决策（2026-12-06，用户澄清优先）

用户明确要求保留 OnePlusOSS 厂商源码谱系，寻找更新的公开 OnePlus 13 GKI/OKI 衍生实现，再选择性合并 Google 更新，而非以纯 ACK 替换 OEM。下列纯 ACK 工作流降级为参考，不作为设备内核基线。
- 首选审计候选： [palazik common 6.6.144](https://github.com/palazik/android_kernel_common_oneplus_sm8750/tree/6.6.144_oneplus13_coloros16) @ 7c4d3772a8db0a7ba1f010ffe87fa9e5cfbd237b。GitHub fork parent cctv18，source OnePlusOSS；实际 merge 父提交 2a8b8b889b839616bbeddbdd457b9c2d7e74cb00 与 Google ACK LTS 712c2cd5cdc1c35470b3142e46622c0a8decc7c4。公开发布记录确认 6.6.143 ColorOS/OOS 构建，6.6.144 源码尚无对应已核实发布或 PJZ110 ColorOS 17 真机证据。与当前官方 common 分叉（ahead 11140 / behind 4），需独立审查厂商差异。
- 次选：Hipuu common 6.6.142 @ 75c2486ddccdde89a560d72ed334d92e7563ec8d，实际 manifest 搭配官方 msm 6028f47f 和 modules/DT d50b305f；适合作为完整 OKI 构建参考。
- LineageOS 24.0 SM8750 6.6.144 @ 01ee97578159bc9cb2a60f559d20510ce33add6a，OnePlus 13 dodge 支持，独立 modules/DT；ROM ABI 不等价于原厂 ColorOS。
- 更合适的 Google 更新源： [android15-6.6-lts](https://android.googlesource.com/kernel/common/+/75935bb82f02aecb14e6ff43ac03116b7a6a4242) @ 75935bb82f02aecb14e6ff43ac03116b7a6a4242，2026-11-25，实际 Linux 6.6.163。优先按该分支与 palazik 已合入的 LTS 父提交审计增量；android15-6.6 主线 6.6.144 的独有安全修复单独核对，Linux stable v6.6.164 最后增量评估。
- 本轮只完成研究与记录，不确认候选最终选定、源码合并、编译或真机兼容。

## 纯 ACK 参考基线（2026-12-06，非设备开发基线）

按用户明确要求：不复用此前源码、补丁、配置、构建产物，仅复用方法。原 6.6.118 候选降级为历史记录；不继续在其上移植功能。
- 新的干净构建分支：[integration/fusion-v3-upstream-20261206](https://github.com/Zhanfg/OnePlus13-kernel/tree/integration/fusion-v3-upstream-20261206)，提交 ddaf27a2620cf2c6e84aad08bd87075ce82a6ee3；工作树重新生成，34 项 Google manifest 固定 SHA。
- ACK android15-6.6 最新提交 79b0613b1469034890f89c55eca1f22691874e5b（6.6.144，2026-12-03），Linux stable v6.6.164（2026-12-06）实际 commit 5988c32aec6c8c13172e7cbec889a6f68e1baf6c。
- OnePlusOSS 三套源与 manifest 当前仍是公开旧厂商来源，只用于适配参考；没有确认 ColorOS 17 的对应源码。
- [新 ACK baseline CI #47654265440](https://github.com/Zhanfg/OnePlus13-kernel/actions/runs/47654265440) 已实际启动，首次查询 in_progress，未确认构建成功。先验证 pristine ACK，再合入真实 Linux stable 更新，随后独立移植厂商兼容和功能；不得将 6.6.144 或 6.6.164 称为已适配 PJZ110 的刷机产物。
- 以前的源码分支与构建分支保留只读审计，不作为新工程输入。

## 已有事实

- Fusion-Control 新建公开仓库；当前只建立规范、功能清单、协议草案、路线与来源记录。
- OnePlus13-kernel 存在 integration/fusion-v3-fullstack 分支及 config gate、目标配置片段和 preflight 工作流；已报告宿主预检通过，并非完整内核编译。
- KernelPatch-Public 的 refactor/dual-backend-runtime 已有 ABI v1、只读 native 握手及部分生命周期修复；native 当前 NOT_READY；LKM 完整移植未完成。
- PatchNest 已有统一仓库、catalog 设计及双后端只读探测分支。
- Nova 源码参考点：1439545f12bffe0263690ba862139b70ee5f20cf。在线 KPM 商店未核实。

## Fusion V3 旧内核 P1（已废弃为开发基线，保留审计）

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
