# Minimal Android probe app

CPU-only is the default and is what public CI builds. It ships the original
fixed fixtures and stock ORT CPU runtime. No QNN AAR, model from npufg, root,
network permission, or device installation is part of CI.

From the video-interpolation directory, with Python 3.12 and official ORT
fixture generation dependencies:

```sh
python -m pip install 'onnx==1.19.1' 'numpy==2.2.4'
python htp_probe.py generate /absolute/fixture
cd android-htp/apk
gradle --no-daemon -PfixtureDirectory=/absolute/fixture :app:assembleCpuDebug
```

Use Android SDK 35, build tools 35.0.0, JDK 17 and Gradle 8.11.1.
The public job validates the signed demo APK locally on its ephemeral
runner and prints an evidence digest. It publishes no APK.

The separate arm64 HTP debug build is opt-in:
`-PenableOfficialHtp=true :app:assembleHtpDebug` plus the same fixture
property. This requests official dependencies under their own licenses;
do not redistribute an HTP build without verifying authorization. No
HTP profile is built or uploaded by default. The app first compares CPU
outputs against both pinned originals and requires CPU-only trace events.
A captured HTP result is still not proof of DSP execution. No Android
instrumentation or device testing is currently claimed.

The separate CI emulator job exercises the same app CPU runner on an official
x86_64 API 35 emulator using a debug-only instrumented test. The explicit
`-PcharonCpuEmulator=true` override is mutually exclusive with HTP and does not
change the default ARM64 package. The job reads back both independent test
outputs and the actual CPU provider trace. It neither publishes an APK nor
proves operation on PJZ110, ARM64, or HTP.
