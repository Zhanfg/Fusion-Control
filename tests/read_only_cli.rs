use serde_json::Value;
use std::io::Write;
use std::process::{Command, Stdio};
use std::thread;
use std::time::{Duration, Instant};

fn invoke(args: &[&str], data: &[u8]) -> (Option<i32>, Value) {
    let mut child = Command::new(env!("CARGO_BIN_EXE_fusionctl"))
        .args(args)
        .stdin(Stdio::piped())
        .stdout(Stdio::piped())
        .spawn()
        .unwrap();
    child.stdin.take().unwrap().write_all(data).unwrap();
    let result = child.wait_with_output().unwrap();
    (
        result.status.code(),
        serde_json::from_slice(&result.stdout).unwrap(),
    )
}

#[test]
fn fixture_queries_return_protocol_envelopes() {
    let (exit, value) = invoke(
        &["--config-stdin", "feature", "get", "vm.virtio_net"],
        include_bytes!("fixtures/kernel.config"),
    );
    assert_eq!(exit, Some(0));
    assert_eq!(value["ok"], true);
    assert_eq!(value["schema_version"], 1);
    assert_eq!(value["result"]["supported"], true);
    assert!(value["result"]["enabled"].is_null());
    assert_eq!(value["result"]["verification"], "config");
}

#[test]
fn no_input_does_not_probe_the_host() {
    let (exit, value) = invoke(&["capabilities"], b"");
    assert_eq!(exit, Some(0));
    let rows = value["result"].as_array().unwrap();
    assert_eq!(rows.len(), 16);
    assert!(rows
        .iter()
        .all(|row| row["supported"].is_null() && row["verification"] == "unknown"));
}

#[test]
fn rejects_mutations_and_keeps_error_envelopes_stable() {
    for (args, code) in [
        (&["apply", "arbitrary"][..], "invalid_command"),
        (&["feature", "get", "vm.unknown"], "unknown_feature"),
    ] {
        let (exit, value) = invoke(args, b"");
        assert_eq!(exit, Some(2));
        assert_eq!(value["ok"], false);
        assert_eq!(value["error"]["code"], code);
        assert!(value.get("result").is_none());
    }
}

#[test]
fn isolated_fourk_image_config_covers_the_required_options_without_runtime_claims() {
    let (exit, value) = invoke(
        &["--config-stdin", "capabilities"],
        include_bytes!("fixtures/fusion-4k-image.config"),
    );
    assert_eq!(exit, Some(0));
    let rows = value["result"].as_array().unwrap();
    for id in [
        "kernel.page_4k",
        "container.sysv_ipc",
        "container.posix_mqueue",
        "container.ipc_namespace",
        "container.cgroup_pids",
        "container.cgroup_device",
        "container.checkpoint_restore",
        "container.bridge_netfilter",
        "container.netfilter_addrtype",
        "container.devtmpfs",
        "vm.virtio_mmio",
        "vm.vhost_net",
        "container.pid_namespace",
        "container.user_namespace",
        "vm.virtio_net",
    ] {
        let row = rows.iter().find(|row| row["id"] == id).unwrap();
        assert_eq!(row["supported"], true, "{id}");
        assert_eq!(row["verification"], "config", "{id}");
        assert_eq!(row["state"], "unknown", "{id}");
        assert!(row["enabled"].is_null(), "{id}");
    }
    let kvm = rows.iter().find(|row| row["id"] == "vm.kvm").unwrap();
    assert!(kvm["supported"].is_null());
    assert_eq!(kvm["verification"], "unknown");
}

#[test]
fn status_is_local_metadata_and_does_not_read_stdin() {
    let mut child = Command::new(env!("CARGO_BIN_EXE_fusionctl"))
        .arg("status")
        .stdin(Stdio::piped())
        .stdout(Stdio::piped())
        .spawn()
        .unwrap();
    // Hold the pipe open without writing. A status implementation that reads
    // stdin would block here; there is no racing write to a closed pipe.
    let stdin = child.stdin.take().unwrap();
    let start = Instant::now();
    while child.try_wait().unwrap().is_none() {
        if start.elapsed() >= Duration::from_secs(10) {
            child.kill().ok();
            child.wait().unwrap();
            panic!("status waited for stdin");
        }
        thread::sleep(Duration::from_millis(10));
    }
    drop(stdin);
    let output = child.wait_with_output().unwrap();
    let exit = output.status.code();
    let response: Value = serde_json::from_slice(&output.stdout).unwrap();
    assert_eq!(exit, Some(0));
    assert_eq!(response["result"]["kind"], "status");
    assert_eq!(response["result"]["version"], env!("CARGO_PKG_VERSION"));
    assert_eq!(response["result"]["runtime_probe_performed"], false);
    assert_eq!(response["result"]["runtime_state"], "unknown");
    let (_, registry) = invoke(&["capabilities"], b"");
    let count = registry["result"].as_array().unwrap().len() as u64;
    assert_eq!(response["result"]["registered_capabilities"], count);
    let (exit, response) = invoke(&["--config-stdin", "status"], b"");
    assert_eq!(exit, Some(2));
    assert_eq!(response["error"]["code"], "invalid_command");
}
