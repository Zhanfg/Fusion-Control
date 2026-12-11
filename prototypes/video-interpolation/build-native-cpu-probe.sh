#!/usr/bin/env bash
# Link against an explicitly supplied, independently acquired ORT 1.23.2 library.
set -euo pipefail
if (( $# != 5 )); then
    echo "usage: $0 PYTHON ORT_INCLUDE_DIR ORT_LIBRARY FIXTURE NEW_BUILD_DIR" >&2
    exit 2
fi
python=$1
headers=$(realpath "$2")
runtime=$(realpath "$3")
fixture=$4
out=$5
root=$(cd -- "$(dirname -- "$0")" && pwd)
test -f "$headers/onnxruntime_cxx_api.h" && test -f "$runtime"
mkdir -- "$out"
"$python" "$root/native_probe_fixture.py" export-header "$fixture" "$out/probe_fixture.h"
# The ORT SONAME must resolve to the supplied library, rather than a host copy.
ln -s -- "$runtime" "$out/libonnxruntime.so.1"
"${CXX:-c++}" -std=c++17 -Wall -Wextra -Werror -O2 -isystem "$headers" -I "$out" \
    "$root/htp_native_cpu_probe.cpp" "$runtime" '-Wl,-rpath,$ORIGIN' -o "$out/charon-native-cpu-probe"
