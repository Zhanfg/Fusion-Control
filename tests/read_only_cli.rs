use serde_json::Value;
use std::io::Write;
use std::process::{Command, Stdio};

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
    assert_eq!(rows.len(), 4);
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
