# Charon target firmware — PJZ110 ColorOS 17.0.1.202(CN01)

Confirmed project acceptance target for both Charon 6.6 and Charon-Next 6.18 (2026-12-11 China time).

- Device: OnePlus 13, PJZ110, China CN01.
- ColorOS: 17.0.1.202(CN01), Android 17.
- OTA build: PJZ110_11.F.10_2100_202611130306.
- Security patch: 2026-11-01.
- Public full-package index size: 8.72 GB (rounded).
- Public index MD5: `ec8c5cee5e0fa04d89fd6ece03069216` (not independently verified against downloaded bytes).

## Acquisition references

- https://github.com/chlink2025/oplusrom/blob/main/models/%E4%B8%80%E5%8A%A013/latest-update.txt — OTA index with manufacturer download-check URL; resolve at retrieval time, as the latest index may change.
- https://fwatlas.com/oneplus/oneplus-13/pjz110-17-0-1-202-cn01-pjz110-11-f-10-2100-202611130306 — version-specific full package index.
- https://github.com/Zhanfg/OnePlus13-kernel/blob/6ef98198ce1bcb5a3c66d42f42efa5ed7d12c3ed/docs/PJZ110-STOCK-EVIDENCE.md — existing offline evidence collector/runbook.

## Acceptance work

Obtain the exact full OTA from the manufacturer distribution endpoint; validate OTA metadata, package integrity and provenance before accepting extracted evidence. Prefer HTTP range or streamed extraction if supported; otherwise use a sufficiently sized ephemeral CI runner, not permanent VPS storage. Do not substitute 16.x or another 17.x release. Extract boot, init_boot, vendor_boot, dtbo, and available vendor_dlkm/system_dlkm/odm_dlkm partitions plus their load metadata, module CRCs, dependencies, signatures, and provider identities. Capture build fingerprint and hashes. Reconcile the exact PM8008 DT/provider and module names, and run the existing candidate ABI/dependency/signature acceptance gates for both kernel lines. Preserve module signing and security checks; do not mix modules between unrelated builds. Retain only necessary permitted evidence and clean temporary OTA/images after verification. No automatic flashing.

Current status: target identity and public indexes confirmed; firmware bytes, direct CDN reachability, extracted stock evidence and device compatibility remain unverified. This note is not flash authorization.
