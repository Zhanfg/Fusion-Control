# Clang 20 PGO / ThinLTO / BOLT reusable checkpoint

This is an experiment; do not use it for the Charon 6.6 Preview 01. That build remains pinned to Clang 18.

## Binaries and immutable fingerprints

| Download | Archive SHA-256 (GitHub metadata) | Inner tar SHA-256 (verified in replay evidence) |
|---|---|---|
| [PGO + ThinLTO compiler](https://github.com/Zhanfg/OnePlus13-kernel/actions/runs/48328721204/artifacts/16313596011) | `d60633f327cc352d355e0e31305dc7f3861ba03885b43e9086a394c42f7c2e3d` | `bd8f7db1cffa3decd5801976fdace3d29b331713604851a1be754944f272f827` |
| [BOLT compiler and linker](https://github.com/Zhanfg/OnePlus13-kernel/actions/runs/48411339626/artifacts/16338905521) | `ba0cca7ebb66200d27ed9ac9d5991709c6c1fe30af8dfa440b014c78fc0e3a4e` | `2f9ced1e49f75fea99da8fde3537c6809e6bd2a79adba6833666f5f5fa6ad00e` |

Resolved executable SHA-256 in the verified replay evidence:

| Variant | clang | ld.lld |
|---|---|---|
| PGO | `5c3f1f470efe83c5e037c9976accc6909ff2372a16935a7b22ca4b0ed3808113` | `591d268a806b63c60e4ec75d4f4c12d02ae7b038d87f0546368b26fb250108d0` |
| BOLT | `fa87d73377732dca3506516937e376ec222d0a49fa6b6e783431cb332d8bec4d` | `22838fb45e29e9aad577ac5e9264da1a29bf47e667fd1e4a62aa722f452053b8` |

Availability checked Dec 10, 2026. Current compiler downloads expire Dec 16, 2026 UTC; avoid depending on old artifact links without checking retention. Re-verify outer, inner and executable digests before reuse. No large binary download was needed for this manifest; GitHub outer hashes are not independent local download verification.

## Independent comparison and replay

- [Completed ABBA](https://github.com/Zhanfg/OnePlus13-kernel/actions/runs/48411863984), frozen control `0c49db4dffe1460d04d8353842728b770bdbcc4c`, Common source `2a4726b11594dd57d0779d2685fad5c81e5ed553`. [Small audited evidence](https://github.com/Zhanfg/OnePlus13-kernel/actions/runs/48411863984/artifacts/16343165101) archive SHA-256 `fa6f26e77b7e531ededd36568ddacbe9c88acb17fca7dd52a4a909e1004792c7`. Matched same-runner times A/B/B/A: 629.03 / 601.98 / 606.16 / 641.18 s. BOLT mean 4.89% lower; configuration, 16,405 export rows and six sampled BTF layouts unchanged. This is not target OEM/phone acceptance.
- [Tool source and apply recipes](https://github.com/Zhanfg/OnePlus13-kernel/blob/0c49db4dffe1460d04d8353842728b770bdbcc4c/.github/workflows/oem-container.yml) pin host BOLT tools run 48392059042, PGO compiler run 48328721204, BOLT training profiles run 48403711215 and optimized rewrite run 48411339626. Preserve tool-source revision `b718bcaf8c198c82f3021447d943401e3ab5bd54`, training source tree, binary/tool/profile hashes, target tuple, flags, and exact signing setup in any replay.
- [Certificate isolation experiment](https://github.com/Zhanfg/OnePlus13-kernel/actions/runs/48420377763) found equal, deterministic test Image bytes under reused **ephemeral lab certificate**, but different bytes under a fresh test certificate; no private key is retained, shipped or reused for a release. Preserve genksyms handling and never hand-edit CRCs.
- A later Preview comparison must pin the same OEM source/config and independently gate the Clang 18 control and the Clang 20 candidate. Start only after the Clang 18 first candidate's build is progressing and the paired input scope is justified; no duplicate repeat of the already verified ABBA.

