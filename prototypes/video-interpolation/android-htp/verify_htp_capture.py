"""Offline content check for an exported Charon HTP probe capture.

This is a consistency check, not hardware attestation. It does not install
anything, connect to a device, execute a model, or trust a device-ID string.
"""
import argparse
import csv
import hashlib
import io
import json
import re
from pathlib import Path

OUTPUTS = {
    "texture.observed.u8": "8423d5af720cd9259e482e85ec456e293d6d5f36cda4e485b418f2e9e0341411",
    "edges.observed.u8": "10a2b601e5e6d05dbf6cf0993fdbe7570b4c10c6438b799c1fb518c487131d6d",
}
QNN = "QNNExecutionProvider"
CSV_FIELDS = [
    "Msg Timestamp", "Message", "Time", "Unit of Measurement",
    "Timing Source", "Event Level", "Event Identifier",
]


def read(path, limit):
    if path.is_symlink() or not path.is_file():
        raise ValueError(f"Expected regular capture file: {path.name}")
    with path.open("rb") as f:
        data = f.read(limit + 1)
    if not 0 < len(data) <= limit:
        raise ValueError(f"Invalid size: {path.name}")
    return data


def sha(data):
    return hashlib.sha256(data).hexdigest()


def exact_type(obj, key, cls):
    if type(obj.get(key)) is not cls:
        raise ValueError(f"Missing or mistyped {key}")
    return obj[key]


def unique_keys(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"Duplicate JSON key: {key}")
        result[key] = value
    return result


def check(directory):
    if directory.is_symlink() or not directory.is_dir():
        raise ValueError("Use a directory containing one intact capture")
    metadata = read(directory / "capture.txt", 4096)
    required = {
        "scope=unattested HTP candidate capture", "model=PJZ110", "soc=SM8750",
        "requested_htp_arch=79", "ort=1.30.0", "cpu_fallback=disabled",
        "requires_external_trace_review=true",
    }
    claims = metadata.decode("utf-8").splitlines()
    if len(claims) != len(required) or set(claims) != required:
        raise ValueError("Capture admission metadata is not the expected schema")

    for name, expected in OUTPUTS.items():
        actual = read(directory / name, 72)
        if len(actual) != 72 or sha(actual) != expected:
            raise ValueError(f"Original fixture output did not match: {name}")

    traces = [p for p in directory.iterdir() if re.fullmatch(r"ort-profile[^/]*\.json", p.name)]
    if len(traces) != 1:
        raise ValueError("Expected exactly one ORT profile")
    trace = read(traces[0], 4 << 20)
    events = json.loads(trace, object_pairs_hook=unique_keys)
    if not isinstance(events, list) or not all(isinstance(e, dict) for e in events):
        raise ValueError("Expected list of ORT event objects")

    dispatched = {}
    for event in events:
        if event.get("cat") != "Node" or not str(event.get("name", "")).endswith("_kernel_time"):
            continue
        args = exact_type(event, "args", dict)
        if args.get("provider") != QNN:
            raise ValueError("Non-QNN or unlabelled ORT node in capture")
        # The plugin obtains this parent name from the same ORT event.
        key = (event["name"], exact_type(event, "pid", int), exact_type(event, "tid", int))
        dispatched.setdefault(key, set()).add(exact_type(event, "ts", int))
    if sum(map(len, dispatched.values())) < 2:
        raise ValueError("Fewer than two distinct ORT QNN executions")

    backend = set()
    for event in events:
        args = event.get("args")
        if not isinstance(args, dict) or args.get("qnn_operation") != "execute":
            continue
        if (args.get("qnn_timing_source"), args.get("qnn_event_type"), args.get("level")) != (
            "BACKEND", "EXECUTE", "ROOT"
        ):
            continue
        key = (exact_type(args, "parent_ort_node", str), exact_type(event, "pid", int),
               exact_type(event, "tid", int))
        if key not in dispatched or exact_type(event, "dur", int) <= 0:
            continue
        backend.add((key, exact_type(event, "ts", int)))
    paired = sum(min(len(timestamps), sum(parent == key for parent, _ in backend))
                 for key, timestamps in dispatched.items())
    if paired < 2:
        raise ValueError("Missing distinct positive QAIRT execute events linked to ORT QNN nodes")

    provider = read(directory / "qnn-profile.csv", 4 << 20)
    rows = csv.DictReader(io.StringIO(provider.decode("utf-8")), strict=True)
    if rows.fieldnames not in (CSV_FIELDS, CSV_FIELDS + ["ONNX Source Ops"]):
        raise ValueError("Unexpected provider CSV schema")
    execute = 0
    device = 0
    for row in rows:
        if None in row or None in row.values():
            raise ValueError("Ill-formed provider CSV row")
        if row["Timing Source"] == "BACKEND":
            if row["Message"] == "EXECUTE" and row["Event Level"] == "ROOT":
                execute += 1
            if row["Message"] == "EXECUTE DEVICE":
                device += 1
    if execute < 2:
        raise ValueError("Provider CSV lacks two backend execute roots")
    return {
        "result": "content-consistent-unattested",
        "architecture_claim": "HTP v79 (not attested)",
        "observed_bytes": 144,
        "distinct_ort_backend_roots": len(backend),
        "paired_ort_dispatch_count": paired,
        "provider_csv_execute_roots": execute,
        "provider_csv_execute_device_rows": device,
        "ort_profile_sha256": sha(trace),
        "provider_csv_sha256": sha(provider),
        "device_attestation": False,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path)
    args = parser.parse_args()
    try:
        result = check(args.directory)
    except (OSError, ValueError, csv.Error) as e:
        parser.exit(1, f"Capture not admitted: {e}\n")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
