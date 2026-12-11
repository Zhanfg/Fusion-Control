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

The CPU requirements are for the verified Linux host reference **only**.
On a supported ARM64 system with an independently installed official,
QNN-enabled runtime, the explicit experimental option
`--backend qnn-htp` requests the HTP v79 path, disables CPU fallback and
CPU-side graph I/O quantization, and saves the ORT provider trace plus QNN
profiling output. A CPU-only package cannot pass that mode. Neither the
requested backend name, a positive return code, nor a package that merely
ships a v79 library proves a run on the PJZ110 DSP. Review a contemporaneous
QAIRT/HTP execution trace against the exact device, model and numerics.
The runner does not install an Android app, touch SELinux/DSP protections,
ship Qualcomm libraries, or control clocks/thermal policies.

Verified on the host: ONNX checker, ORT CPU provider trace, six tests,
and both cases byte-for-byte, with model SHA-256
`c12b65892fd48cb0e8a8d1e39425db890c60fe0fd3bddb7959f99900b7b813bf`.
No HTP device dispatch, speed, frame-generation quality, context cache,
or real-time claims from this result.

- [Qualcomm QAIRT HTP backend documentation](https://docs.qualcomm.com/bundle/publicresource/topics/80-63442-10/htp_backend.html)
- [ONNX Runtime QNN EP: options, fallback and profiling](https://onnxruntime.ai/docs/execution-providers/QNN-ExecutionProvider)
