#!/usr/bin/env bash
set -euo pipefail
apk=$1
test_apk=$2
fixture=$3
scratch=$4
adb=(adb -s emulator-5554)
mkdir -p "$scratch"
"${adb[@]}" install "$apk"
"${adb[@]}" install -t "$test_apk"
"${adb[@]}" shell am instrument -w -r org.charon.probe.cpu.test/org.charon.probe.CpuReferenceInstrumentation |
  tr -d '\r' | tee "$scratch/result.txt"
grep -Fx 'INSTRUMENTATION_RESULT: charon_result=CPU_API35_X86_64_OK' "$scratch/result.txt"
grep -Fx 'INSTRUMENTATION_CODE: -1' "$scratch/result.txt"
prefix=files/cpu-ci/result
for case in texture edges; do
  "${adb[@]}" exec-out run-as org.charon.probe.cpu cat "$prefix/$case.observed.u8" > "$scratch/$case.u8"
  test "$(wc -c < "$scratch/$case.u8")" -eq 72
  cmp "$scratch/$case.u8" "$fixture/$case.expected.u8"
  sha256sum "$scratch/$case.u8"
done
mapfile -t profiles < <("${adb[@]}" shell run-as org.charon.probe.cpu ls "$prefix" |
  tr -d '\r' | grep -E '^ort-profile[^/]*\.json$')
test "${#profiles[@]}" -eq 1
"${adb[@]}" exec-out run-as org.charon.probe.cpu cat "$prefix/${profiles[0]}" > "$scratch/ort.json"
python - "$scratch/ort.json" <<'PY'
import hashlib, json, pathlib, sys
trace = pathlib.Path(sys.argv[1]).read_bytes()
assert 0 < len(trace) <= 1048576
events = [e for e in json.loads(trace) if e.get("cat") == "Node" and e.get("name", "").endswith("_kernel_time")]
assert len(events) >= 2
assert {e["args"]["provider"] for e in events} == {"CPUExecutionProvider"}
print("Android x86_64 API 35; 144 exact output bytes; CPU events:", len(events))
print("Actual ORT profile SHA256:", hashlib.sha256(trace).hexdigest())
PY
