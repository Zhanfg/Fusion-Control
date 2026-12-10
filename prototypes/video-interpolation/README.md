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
