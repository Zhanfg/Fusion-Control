#!/usr/bin/env python3
"""Build a C++ header from, or check native CPU evidence for, the original trusted fixture."""
import argparse
import json
from pathlib import Path

from htp_probe import CASES, digest, verify_bytes

MODEL_SHA = "c12b65892fd48cb0e8a8d1e39425db890c60fe0fd3bddb7959f99900b7b813bf"


def export_header(model, cases, out):
    chunks = ["#pragma once\n#include <array>\n#include <cstdint>\n"]

    def emit(name, data):
        body = ",\n".join("    " + ", ".join(map(str, data[i:i+16]))
                         for i in range(0, len(data), 16))
        chunks.append(f"inline constexpr std::array<uint8_t, {len(data)}> {name}{{\n{body}\n}};\n")

    emit("probe_model", model)
    for case in CASES:
        emit(f"probe_{case}_input", cases[case][0])
        emit(f"probe_{case}_expected", cases[case][1])
    with out.open("x", encoding="ascii") as f:
        f.write("\n".join(chunks))


def check_evidence(cases, root):
    traces = list(root.glob("ort-profile*.json"))
    if len(traces) != 1 or not 0 < traces[0].stat().st_size <= (1 << 20):
        raise ValueError("missing, oversize or ambiguous native ORT trace")
    trace = traces[0].read_bytes()
    kernels = [e for e in json.loads(trace)
               if e.get("cat") == "Node" and e.get("name","").endswith("_kernel_time")]
    providers = {e.get("args", {}).get("provider") for e in kernels}
    if not kernels or providers != {"CPUExecutionProvider"}:
        raise ValueError("expected a CPU-only native execution trace")
    output = {}
    for name, (_, expected) in cases.items():
        found = root / (name + ".observed.u8")
        if found.stat().st_size != len(expected) or found.read_bytes() != expected:
            raise ValueError("native observation differs: " + name)
        output[name] = {"sha256": digest(expected), "output_values": len(expected)}
    return {"compute_providers": sorted(providers), "kernel_events": len(kernels),
            "outputs": output, "trace_sha256": digest(trace), "model_sha256": MODEL_SHA,
            "htp_hardware_verified": False}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("action", choices=("export-header", "verify-cpu"))
    p.add_argument("fixture", type=Path)
    p.add_argument("path", type=Path)
    a = p.parse_args()
    try:
        model, cases = verify_bytes(a.fixture)
        if digest(model) != MODEL_SHA:
            raise ValueError("not the independently verified probe serialization")
        if a.action == "export-header":
            export_header(model, cases, a.path)
        else:
            print(json.dumps(check_evidence(cases, a.path), indent=2, sort_keys=True))
    except (ValueError, OSError, KeyError, TypeError) as err:
        p.exit(1, "Rejected native control: " + str(err) + "\n")


if __name__ == "__main__":
    main()
