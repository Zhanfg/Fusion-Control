# Charon video interpolation: CPU reference v0

Stand-alone offline prototype, not a kernel patch and not application interception. It accepts progressive 8-bit YUV420 Y4M and emits another Y4M video at double the exact rational frame rate, preserving original frames and total duration. Its coarse global motion estimate is warped/blended at the midpoint; likely cuts hold the earlier frame and the final frame is duplicated. No audio, variable-rate content, per-frame tags, HDR, mobile runtime or real-time performance claims. CPU is the explicit control, not inferred NPU success.

```sh
ffmpeg -v error -i input.mp4 -an -pix_fmt yuv420p -f yuv4mpegpipe - \
  | python3 interpolate.py > output.y4m
python3 -m unittest -v test_interpolate
```

For a file to keep, write to a temporary filename and move only after successful exit; enable pipefail for the example. The reference is intentionally limited to an offline baseline, not a drop-in production motion model. Independent synthetic tests cover a known moving frame, a cut, static and terminal timing, malformed and truncated streams.

Next: use a supported official QAIRT SDK and self-authored quantized graph to prove HTP v79 execution on SM8750 before integrating an authorized flow model. Record firmware/API versions, actual backend, and CPU-versus-HTP numerics and execution time. Pin cache identity to SDK/backend, HTP arch, firmware/App ABI, model digest, tensor/compile metadata; validate the vendor context and regenerate on mismatch. Start with explicit copies, then measure and validate AHardwareBuffer/Vulkan import, HTP buffer registration, acquire/release fences, and bounded queue pacing. Use documented thermal/performance hints and observe power; no direct GMU or DVFS writes. No archived binaries or models are dependencies.

- [Qualcomm AI Runtime overview](https://docs.qualcomm.com/nav/home/QNN_general_overview.html?product=924033590759186372)
- [Android Native Hardware Buffer](https://developer.android.com/ndk/reference/group/a-hardware-buffer)

## HTP admission micrograph (host reference verified)

`htp_probe.py` generates an original deterministic UINT8 QDQ convolution:
two input channels, two output channels and two fixtures exercising
texture, signed stencil arithmetic and both saturation edges. It
writes an ONNX graph, raw input and expected tensors, and a hash manifest.
The independent integer reference makes all 144 expected output bytes
checkable. It is not an optical-flow model and has no dependency on the
npufg model, native libraries, or archived QAIRT binaries.

```sh
python -m pip install -r requirements-probe-cpu.txt
python -m unittest -v test_htp_probe
python htp_probe.py generate fixture
python htp_probe.py run fixture cpu-result --backend cpu
```

The pinned dependencies are a Linux CPU reference **only**. The former
`--backend qnn-htp` request now fails before creating an evidence directory:
[ORT v1.23.2's actual parser](https://github.com/microsoft/onnxruntime/blob/v1.23.2/onnxruntime/core/providers/qnn/qnn_execution_provider.cc#L152-L166)
does not recognize `79` and only logs a warning, leaving the architecture
unset. Architecture autodetection, an available QNN provider, or a matching
numerical result is not an independent HTP v79 receipt. The next device
harness needs an exact reviewed upstream revision that recognizes v79, a
compatible official QAIRT SDK/library set, no CPU fallback, and real device
and provider execution traces. No npufg binaries/models, generic production
allowlist, or changes to DSP/SELinux/access protections are used.

Verified on the host: ONNX checker, ORT CPU provider trace, six tests,
and both cases byte-for-byte, with model SHA-256
`c12b65892fd48cb0e8a8d1e39425db890c60fe0fd3bddb7959f99900b7b813bf`.
No HTP device dispatch, speed, frame-generation quality, context cache,
or real-time claims from this result.

- [Qualcomm QAIRT HTP backend documentation](https://docs.qualcomm.com/bundle/publicresource/topics/80-63442-10/htp_backend.html)
- [ONNX Runtime QNN EP: options, fallback and profiling](https://onnxruntime.ai/docs/execution-providers/QNN-ExecutionProvider)

Source-only candidate for a future Android harness: [QNN EP commit `31a5868`](https://github.com/onnxruntime/onnxruntime-qnn/blob/31a5868a977adefb8aefc0cb982a225f4bfcd8de/onnxruntime/core/providers/qnn/soc_utility/soc_utils.cc#L283-L292) accepts `79`; [its SoC table](https://github.com/onnxruntime/onnxruntime-qnn/blob/31a5868a977adefb8aefc0cb982a225f4bfcd8de/onnxruntime/core/providers/qnn/soc_utility/soc_table.h#L32) maps SM8750 to 79. This is not a selected release, built Android runtime, redistribution approval, or hardware result.

## Native Linux CPU control

A C++17 client now runs both fixed UINT8 cases through the ORT C/C++ API;
it is a control for future native Android work, not a QNN/HTP runner.
Acquire the official [ORT v1.23.2 headers](https://github.com/microsoft/onnxruntime/tree/v1.23.2/include/onnxruntime/core/session)
and the matching Linux shared library separately. No runtime or model from
the reference archive is distributed. With the above Python fixture
generated as `fixture`:

```sh
bash build-native-cpu-probe.sh python3 "$ORT_HEADERS" "$ORT_LIBRARY" fixture cpu-build
env -u LD_LIBRARY_PATH -u LD_PRELOAD ./cpu-build/charon-native-cpu-probe native-result
python3 native_probe_fixture.py verify-cpu fixture native-result
```

The verifier checks exact bytes and CPU-only compute events independently
of the executable's exit status. The runner refuses to overwrite results.
Validated on Linux x86-64; no Android or DSP result is implied.
