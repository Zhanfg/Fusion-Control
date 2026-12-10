# PJZ110 17.0.1.202 CN01 — acquisition evidence

2026-12-11 China time. Read-only probes performed from the authorized RainYun VPS. No device or candidate modified.

Public catalog API: https://roms.danielspringer.at/api/ota.php?model=PJZ110&region=CN (documented by OPxFlasher). Exactly one matching record for the target OTA build.

- Release ID: `4171da80f12aa62ffa4ae82b`
- Model/region: PJZ110 / CN
- Version: `PJZ110_17.0.1.202(CN01)`
- OTA: `PJZ110_11.F.10_2100_202611130306`
- Exact indexed size: 9362396418 bytes (9.36 GB / 8.72 GiB)
- Indexed MD5: `ec8c5cee5e0fa04d89fd6ece03069216` (agrees with FWAtlas; not a verified download hash).

## Actual probes

| Source | Result |
|---|---|
| chlink2025/oplusrom latest-update index | Exact version and build found; manufacturer downloadCheck returns JSON, not a ZIP |
| Daniel Springer public OTA API | Catalog JSON returned; exact target found; manufacturer source_url host component-ota-cn.allawntech.com |
| Manufacturer source_url (range GET and ordinary GET) | HTTP 200, application/json, business responseCode 2306, body null; no package or CDN URL obtained |
| FWAtlas exact release download | HTTP 403 from VPS |
| yun.daxiaamu.com exact version folder | HTTP 403 from VPS |

No actual package bytes obtained. No OTA SHA-256, partition extraction, stock fingerprint, module CRC/signature acceptance, or flash authorization. Do not substitute a modified flasher package, another region, or an older release. Do not treat HTTP 200 for a JSON error as a successful download. Respect download access restrictions. Requery documented public catalog when a valid official link is available; use the existing offline collector at https://github.com/Zhanfg/OnePlus13-kernel/blob/6ef98198ce1bcb5a3c66d42f42efa5ed7d12c3ed/docs/PJZ110-STOCK-EVIDENCE.md. Use disposable runner or temporary workspace with adequate free space and archive only permitted evidence privately. No full OTA retained on VPS; no failed large download dispatched.

Preview 01 OEM replay 48603056506 was still in progress when checked; do not cancel or duplicate it. Stock target evidence is a separate blocking gate.
