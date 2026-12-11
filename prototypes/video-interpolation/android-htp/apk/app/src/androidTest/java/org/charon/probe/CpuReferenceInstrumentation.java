package org.charon.probe;

import android.app.Activity;
import android.app.Instrumentation;
import android.os.Build;
import android.os.Bundle;
import java.nio.file.Files;
import java.util.List;

/** Standalone Android runtime smoke test; no test hooks shipped in the app APK. */
public final class CpuReferenceInstrumentation extends Instrumentation {
    @Override public void onCreate(Bundle args) {
        super.onCreate(args);
        start();
    }

    @Override public void onStart() {
        var result = new Bundle();
        try {
            if (!"org.charon.probe.cpu".equals(getTargetContext().getPackageName()))
                throw new IllegalStateException("Wrong target package");
            if (Build.VERSION.SDK_INT != 35 || !"x86_64".equals(Build.SUPPORTED_ABIS[0]))
                throw new IllegalStateException("Expected the x86_64 API 35 CI emulator");
            var root = Files.createDirectory(getTargetContext().getFilesDir().toPath().resolve("cpu-ci"));
            var fixtures = Files.createDirectory(root.resolve("fixture"));
            for (String file : List.of("probe.onnx", "texture.input.u8", "texture.expected.u8",
                    "edges.input.u8", "edges.expected.u8")) {
                try (var stream = getTargetContext().getAssets().open(file)) {
                    Files.copy(stream, fixtures.resolve(file));
                }
            }
            CpuControl.run(fixtures, root.resolve("result"));
            result.putString("charon_result", "CPU_API35_X86_64_OK");
            finish(Activity.RESULT_OK, result);
        } catch (Exception | LinkageError failure) {
            result.putString("charon_error", failure.getClass().getName() + ": " + failure.getMessage());
            finish(Activity.RESULT_CANCELED, result);
        }
    }
}
