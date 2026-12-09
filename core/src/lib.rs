use serde::Serialize;

pub const MAX_CONFIG_BYTES: usize = 1024 * 1024;
pub const SCHEMA_VERSION: u8 = 1;

#[derive(Clone, Copy)]
struct Feature {
    id: &'static str,
    symbol: &'static str,
}

const FEATURES: [Feature; 38] = [
    Feature {
        id: "container.pid_namespace",
        symbol: "CONFIG_PID_NS",
    },
    Feature {
        id: "container.user_namespace",
        symbol: "CONFIG_USER_NS",
    },
    Feature {
        id: "vm.kvm",
        symbol: "CONFIG_KVM",
    },
    Feature {
        id: "vm.virtio_net",
        symbol: "CONFIG_VIRTIO_NET",
    },
    Feature {
        id: "kernel.page_4k",
        symbol: "CONFIG_ARM64_4K_PAGES",
    },
    Feature {
        id: "container.sysv_ipc",
        symbol: "CONFIG_SYSVIPC",
    },
    Feature {
        id: "container.posix_mqueue",
        symbol: "CONFIG_POSIX_MQUEUE",
    },
    Feature {
        id: "container.ipc_namespace",
        symbol: "CONFIG_IPC_NS",
    },
    Feature {
        id: "container.cgroup_pids",
        symbol: "CONFIG_CGROUP_PIDS",
    },
    Feature {
        id: "container.cgroup_device",
        symbol: "CONFIG_CGROUP_DEVICE",
    },
    Feature {
        id: "container.checkpoint_restore",
        symbol: "CONFIG_CHECKPOINT_RESTORE",
    },
    Feature {
        id: "container.bridge_netfilter",
        symbol: "CONFIG_BRIDGE_NETFILTER",
    },
    Feature {
        id: "container.netfilter_addrtype",
        symbol: "CONFIG_NETFILTER_XT_MATCH_ADDRTYPE",
    },
    Feature {
        id: "container.devtmpfs",
        symbol: "CONFIG_DEVTMPFS",
    },
    Feature {
        id: "vm.virtio_mmio",
        symbol: "CONFIG_VIRTIO_MMIO",
    },
    Feature {
        id: "vm.vhost_net",
        symbol: "CONFIG_VHOST_NET",
    },
    Feature {
        id: "memory.swap",
        symbol: "CONFIG_SWAP",
    },
    Feature {
        id: "memory.zram",
        symbol: "CONFIG_ZRAM",
    },
    Feature {
        id: "memory.zram_writeback",
        symbol: "CONFIG_ZRAM_WRITEBACK",
    },
    Feature {
        id: "memory.zram_multi_comp",
        symbol: "CONFIG_ZRAM_MULTI_COMP",
    },
    Feature {
        id: "memory.zram_lz4_default",
        symbol: "CONFIG_ZRAM_DEF_COMP_LZ4",
    },
    Feature {
        id: "memory.zswap",
        symbol: "CONFIG_ZSWAP",
    },
    Feature {
        id: "network.tcp_cubic",
        symbol: "CONFIG_TCP_CONG_CUBIC",
    },
    Feature {
        id: "network.tcp_bbr",
        symbol: "CONFIG_TCP_CONG_BBR",
    },
    Feature {
        id: "network.qdisc_cake",
        symbol: "CONFIG_NET_SCH_CAKE",
    },
    Feature {
        id: "network.qdisc_fq",
        symbol: "CONFIG_NET_SCH_FQ",
    },
    Feature {
        id: "network.qdisc_fq_codel",
        symbol: "CONFIG_NET_SCH_FQ_CODEL",
    },
    Feature {
        id: "network.qdisc_pie",
        symbol: "CONFIG_NET_SCH_PIE",
    },
    Feature {
        id: "storage.f2fs",
        symbol: "CONFIG_F2FS_FS",
    },
    Feature {
        id: "storage.f2fs_compression",
        symbol: "CONFIG_F2FS_FS_COMPRESSION",
    },
    Feature {
        id: "storage.f2fs_lzo",
        symbol: "CONFIG_F2FS_FS_LZO",
    },
    Feature {
        id: "storage.f2fs_lzo_rle",
        symbol: "CONFIG_F2FS_FS_LZORLE",
    },
    Feature {
        id: "storage.f2fs_lz4",
        symbol: "CONFIG_F2FS_FS_LZ4",
    },
    Feature {
        id: "storage.f2fs_lz4hc",
        symbol: "CONFIG_F2FS_FS_LZ4HC",
    },
    Feature {
        id: "storage.f2fs_zstd",
        symbol: "CONFIG_F2FS_FS_ZSTD",
    },
    Feature {
        id: "storage.tmpfs",
        symbol: "CONFIG_TMPFS",
    },
    Feature {
        id: "storage.tmpfs_posix_acl",
        symbol: "CONFIG_TMPFS_POSIX_ACL",
    },
    Feature {
        id: "storage.tmpfs_xattr",
        symbol: "CONFIG_TMPFS_XATTR",
    },
];

#[derive(Clone, Copy, Debug, PartialEq, Eq, Serialize)]
#[serde(rename_all = "snake_case")]
pub enum Verification {
    Unknown,
    Config,
}

#[derive(Clone, Copy, Debug, PartialEq, Eq, Serialize)]
#[serde(rename_all = "snake_case")]
pub enum State {
    Unsupported,
    Unknown,
}

#[derive(Debug, Serialize)]
pub struct Capability {
    pub id: &'static str,
    pub schema_version: u8,
    pub provider: &'static str,
    pub supported: Option<bool>,
    pub enabled: Option<bool>,
    pub requires_reboot: bool,
    pub dependencies: [&'static str; 0],
    pub conflicts: [&'static str; 0],
    pub permission: &'static str,
    pub verification: Verification,
    pub state: State,
    pub last_error: Option<&'static str>,
}

#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub enum ProbeError {
    TooLarge,
    InvalidEncoding,
    ReadFailed,
    InvalidConfig,
    ConflictingConfig,
    UnknownFeature,
    InvalidCommand,
}

impl ProbeError {
    pub fn code(self) -> &'static str {
        match self {
            Self::TooLarge => "input_too_large",
            Self::InvalidEncoding => "invalid_encoding",
            Self::ReadFailed => "input_read_failed",
            Self::InvalidConfig => "invalid_config",
            Self::ConflictingConfig => "conflicting_config",
            Self::UnknownFeature => "unknown_feature",
            Self::InvalidCommand => "invalid_command",
        }
    }
    pub fn message(self) -> &'static str {
        match self {
            Self::TooLarge => "Config input exceeds 1 MiB.",
            Self::InvalidEncoding => "Config input must be UTF-8.",
            Self::ReadFailed => "Could not read config input.",
            Self::InvalidConfig => "A tracked option has an invalid value.",
            Self::ConflictingConfig => "A tracked option has conflicting values.",
            Self::UnknownFeature => "The feature ID is not in this registry.",
            Self::InvalidCommand => {
                "Use status, capabilities or feature get ID. Config queries accept --config-stdin."
            }
        }
    }
}

#[derive(Clone, Copy, Debug, PartialEq, Eq)]
enum ConfigValue {
    BuiltIn,
    Module,
    Off,
}

fn parse_config(input: &[u8]) -> Result<[Option<ConfigValue>; FEATURES.len()], ProbeError> {
    if input.len() > MAX_CONFIG_BYTES {
        return Err(ProbeError::TooLarge);
    }
    let config = std::str::from_utf8(input).map_err(|_| ProbeError::InvalidEncoding)?;
    let mut values = [None; FEATURES.len()];
    for line in config.lines() {
        let (symbol, value) = if let Some(setting) = line.strip_prefix("# ") {
            let Some(symbol) = setting.strip_suffix(" is not set") else {
                continue;
            };
            (symbol, "n")
        } else {
            let Some(pair) = line.split_once('=') else {
                continue;
            };
            pair
        };
        let Some(index) = FEATURES.iter().position(|f| f.symbol == symbol) else {
            continue;
        };
        let value = match value {
            "y" => ConfigValue::BuiltIn,
            "m" => ConfigValue::Module,
            "n" => ConfigValue::Off,
            _ => return Err(ProbeError::InvalidConfig),
        };
        if values[index].is_some_and(|previous| previous != value) {
            return Err(ProbeError::ConflictingConfig);
        }
        values[index] = Some(value);
    }
    Ok(values)
}

pub fn registered_capabilities() -> usize {
    FEATURES.len()
}

pub fn capabilities(config: Option<&[u8]>) -> Result<Vec<Capability>, ProbeError> {
    let values = match config {
        Some(input) => parse_config(input)?,
        None => [None; FEATURES.len()],
    };
    Ok(FEATURES
        .iter()
        .zip(values)
        .map(|(feature, value)| {
            let supported = value.map(|status| status != ConfigValue::Off);
            Capability {
                id: feature.id,
                schema_version: SCHEMA_VERSION,
                provider: "native",
                supported,
                // Neither built-in nor modular Kconfig proves a usable device interface.
                enabled: None,
                requires_reboot: false,
                dependencies: [],
                conflicts: [],
                permission: "kernel.read",
                verification: if value.is_some() {
                    Verification::Config
                } else {
                    Verification::Unknown
                },
                state: if supported == Some(false) {
                    State::Unsupported
                } else {
                    State::Unknown
                },
                last_error: None,
            }
        })
        .collect())
}

pub fn feature(id: &str, config: Option<&[u8]>) -> Result<Capability, ProbeError> {
    if !FEATURES.iter().any(|feature| feature.id == id) {
        return Err(ProbeError::UnknownFeature);
    }
    capabilities(config)?
        .into_iter()
        .find(|feature| feature.id == id)
        .ok_or(ProbeError::UnknownFeature)
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn absent_input_is_unknown() {
        assert!(capabilities(None)
            .unwrap()
            .iter()
            .all(|c| c.supported.is_none()
                && c.enabled.is_none()
                && c.verification == Verification::Unknown));
    }

    #[test]
    fn fixture_preserves_config_vs_runtime_and_missing_vs_disabled() {
        let input = include_bytes!("../../tests/fixtures/kernel.config");
        for (id, expected, verification, state) in [
            (
                "container.pid_namespace",
                Some(false),
                Verification::Config,
                State::Unsupported,
            ),
            (
                "container.user_namespace",
                Some(true),
                Verification::Config,
                State::Unknown,
            ),
            ("vm.kvm", None, Verification::Unknown, State::Unknown),
            (
                "vm.virtio_net",
                Some(true),
                Verification::Config,
                State::Unknown,
            ),
        ] {
            let result = feature(id, Some(input)).unwrap();
            assert_eq!(
                (
                    result.supported,
                    result.enabled,
                    result.verification,
                    result.state
                ),
                (expected, None, verification, state)
            );
        }
    }

    #[test]
    fn conflicts_and_invalid_values_fail_closed() {
        assert_eq!(
            capabilities(Some(b"CONFIG_KVM=y\nCONFIG_KVM=m")).unwrap_err(),
            ProbeError::ConflictingConfig
        );
        assert_eq!(
            capabilities(Some(b"CONFIG_KVM=yes")).unwrap_err(),
            ProbeError::InvalidConfig
        );
        assert!(capabilities(Some(b"CONFIG_KVM=n\n# CONFIG_KVM is not set\n")).is_ok());
    }

    #[test]
    fn size_encoding_and_unknown_ids_are_checked() {
        assert_eq!(
            capabilities(Some(&vec![b' '; MAX_CONFIG_BYTES + 1])).unwrap_err(),
            ProbeError::TooLarge
        );
        assert_eq!(
            capabilities(Some(&[0xff])).unwrap_err(),
            ProbeError::InvalidEncoding
        );
        assert_eq!(
            feature("vm.missing", None).unwrap_err(),
            ProbeError::UnknownFeature
        );
    }
}
