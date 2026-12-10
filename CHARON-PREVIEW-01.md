# Charon Preview 01 delivery gate

**Nothing on this page is approved to flash. No device test is needed yet.**

| Candidate | Frozen input | Build and downloads |
|---|---|---|
| Charon 6.6, PJZ110 | Common `8943dbd15be15eedb07d5df049cecfda0bffc4c0`; control `8be2d7ee4b927905d094ceb048b3d8f553d7194f` | [Full OEM build](https://github.com/Zhanfg/OnePlus13-kernel/actions/runs/48572900017); not the prior separate Common build. [Verified raw Image and input ZIP, offline only](https://github.com/Zhanfg/OnePlus13-kernel/actions/runs/48572900017/artifacts/16431927066); [evidence](https://github.com/Zhanfg/OnePlus13-kernel/actions/runs/48572900017/artifacts/16430733371); [4K module collection replay](https://github.com/Zhanfg/OnePlus13-kernel/actions/runs/48603056506). |
| Charon-Next 6.18, PJZ110 | Common `c22205f6c5bc5c483d45ffd8d39340a505976a2a`; control `b3a67850e72e621b09a7bc6ff2f7861a79a1f6f2` | [Existing full vendor build](https://github.com/Zhanfg/Charon-Next/actions/runs/48452201732), [unvalidated audit archive](https://github.com/Zhanfg/Charon-Next/actions/runs/48452201732/artifacts/16357794912), [image digests and precise dependency report](https://github.com/Zhanfg/Charon-Next/blob/d477c2a336c45e63622c210be5fd7fd49faa482f/docs/PREVIEW-01-ACCEPTANCE.md). |

## Verified Charon 6.6 build result

The 4K OEM build passed; Image SHA-256 `ecca4e12f3c49b7fecbbd884a6b63bc4c7b5ec172d8e37fee3e330e9729de7f4`. The original archive independently hashes to `9f3668da6feb9441181d2e632502d1e332902f41fc5ec4661bc3609238c4bffc`. [Static audit](CHARON-PREVIEW-01-OEM-AUDIT.json) matches all 11,638 existing ColorOS 16 exports and records 27 additions. All ten new module files were missing from the flat dist archive; a packaging-only replay will inspect the correct 4K system_dlkm image from the same build, not mix artifacts. No executable AK3 or approved boot image, and no target ColorOS 17 module trust/ABI claim.

## Charon 6.6 contents (requested, not yet validated on this build)

OnePlus paired OEM source and OEM scheduler, ARM64 4 KiB, Android Clang 18, default ZRAM LZ4 and TCP CUBIC. TMPFS ACL/XATTR, optional CAKE/PIE/FQ-PIE, TCP Brutal, IP set and xt_set, IPv6 NAT, NTFS3 with LZX/XPRESS and ACL. No experimental memory or Clang 20 changes.

## Acceptance before creating an executable AK3

1. Verify the successful OEM build and build-input SHA-256. Check embedded 4K configuration, original module safety settings, actual selected ARM64 modules, module IDs, signing data and the baseline export report.
2. Obtain the matching **exact** ColorOS 17 CN stock firmware; validate the vendor signature and build identity. Compare the actual firmware vendor module imports, CRCs, dependencies, signatures and trust against the frozen candidate and supplied modules. ColorOS 16 is a useful control, not a substitute.
3. For 6.18, resolve the exact PM8008 provider/ordering from the target firmware and DT. Validate TMS/NFC and other required startup modules in the intended boot stage. Signature trailer presence does not prove target kernel trust or AVB compatibility.
4. Prepare a model/build-scoped PJZ110 package only after gates pass. Pair each artifact with its SHA-256 and final module/function list; refuse unknown builds and preserve authorization, signatures and stock boot policy. No automated flashing.

## Recovery preparation

Before any later real-device test, preserve an intact stock recovery route, the exact same-build original `boot`, `init_boot`, `vendor_boot` (and any other partition actually targeted), record current slot and build, and confirm that board-specific recovery/bootloader access is available without assuming Android still boots. Do not mix region/build or restore bootloader, DTBO/vbmeta or another slot by default. Plan recovery for the exact partition write set before approving a test. While these gates are open, **do not install any current image**.
