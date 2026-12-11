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
property. The Maven POM advertises an AI Hub Model License, but the exact
2.53.0 AAR embeds an AI Stack License. The runtime build requires the
operator to review that exact embedded license and record their acceptance
through `-PacceptedQairtLicenseSha256=<reviewed-license-sha256>`. Do not set this
on behalf of someone who has not accepted the terms. Do not assume this
permits standalone redistribution. Public CI never enables this mode.

`-PverifyHtpSource=true :app:assembleHtpDebug` validates the same HTP Java
entry point and manifest against Android SDK and ORT, without resolving or
packaging any Qualcomm libraries. The package ID ends in `.htpcheck` and
cannot validate DSP execution. Public CI checks it but does not upload it. The app first compares CPU
outputs against both pinned originals and requires CPU-only trace events.
A captured HTP result is still not proof of DSP execution. No physical device
or HTP test is currently claimed.

The separate CI emulator job exercises the same app CPU runner on an official
x86_64 API 35 emulator using a debug-only instrumented test. The explicit
`-PcharonCpuEmulator=true` override is mutually exclusive with HTP and does not
change the default ARM64 package. The job reads back both independent test
outputs and the actual CPU provider trace. It neither publishes an APK nor
proves operation on PJZ110, ARM64, or HTP.

### Review an HTP capture offline

Run `python ../verify_htp_capture.py /path/to/one-exported-htp-session` from this
folder. Use the HTP subdirectory of one app-private session from the debug app,
not a device-wide export. The verifier reads the two expected output files, the
capture receipt, and ORT JSON plus provider CSV. It rejects CPU fallback,
missing backend dispatch, corrupt bytes, and unreadable trace schemas. The
result is still an unattested content check. Backend device rows are reported,
not treated as automatic proof of physical PJZ110/HTP v79 execution.
