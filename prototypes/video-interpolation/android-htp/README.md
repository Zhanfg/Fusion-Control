# Android HTP admission component (not an APK)

This runs the original two-case UINT8 micrograph, not optical flow. The
separate Linux CPU control remains on ORT 1.23.2. The Android component
uses the plugin API rather than trying to run the old built-in QNN EP.

Official release candidates for this experiment:

| Component | Maven coordinates |
|---|---|
| ONNX Runtime Android | `com.microsoft.onnxruntime:onnxruntime-android:1.30.0` |
| QNN EP plugin | `com.qualcomm.qti:onnxruntime-android-qnn:2.9.0` |
| QAIRT / QNN Runtime | `com.qualcomm.qti:qnn-runtime:2.53.0` |

[QNN EP release v2.9.0](https://github.com/onnxruntime/onnxruntime-qnn/releases/tag/v2.9.0)
resolves to `b0f366154e2532b552cdb9546537fbecf7c7ff16`. Its [explicit v79 parser](https://github.com/onnxruntime/onnxruntime-qnn/blob/b0f366154e2532b552cdb9546537fbecf7c7ff16/onnxruntime/core/providers/qnn/qnn_execution_provider.cc#L290-L308)
recognizes `79`. The published arm64 AAR catalogs actually list
`libonnxruntime_providers_qnn.so`, `libQnnHtp.so`, and both v79 library
members. A catalog entry is not proof of device trust or execution.

An app must pass its own extracted native library directory, app-private
fixtures/output, and the unmodified Android `Build.MODEL` and `Build.SOC_MODEL`
values (API 31+). No root or external permissions are required by the
component. An app using it must use only legitimately obtained official
dependencies and keep the packaged DSP libraries intact. No Gradle app,
APK, SDK/library redistribution, or device authorization is supplied here.
Check the runtime's separate Qualcomm license before redistribution.

The harness requires one QNN NPU, requests explicit SM8750 (69) / v79,
disables CPU fallback, validates graph and tensor hashes and byte-compares
output. It preserves raw ORT and QNN profiles for review. Its result is
explicitly an unverified capture: an independently reviewed
QNN/HTP dispatch trace and actual device/build identity are still required.
Do not ask for a phone test until an authorized app package is ready.

Host verification used the unmodified official ORT Android 1.30.0
`classes.jar` (SHA-256
`65e2e2d76d672253aaf0792a06c71cc40d09b0e2e251ccf925bee7175b91a1b0`):
`javac --release 11 -Xlint:all -Werror` passed. The supplied desktop
negative check rejected before reading fixtures or loading native ORT.
No reference npufg assets or binaries are involved.
