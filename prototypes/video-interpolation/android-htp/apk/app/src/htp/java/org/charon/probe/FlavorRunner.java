package org.charon.probe;
import android.app.Activity;
import android.os.Build;
import java.nio.file.Path;
final class FlavorRunner {
    static String description() { return "实验版：先做 CPU 对照，再尝试 HTP v79。成功后仍需独立核对执行记录。"; }
    static String run(Activity activity, Path fixture, Path session) throws Exception {
        HtpAdmission.capture(Path.of(activity.getApplicationInfo().nativeLibraryDir), fixture,
            session.resolve("htp"), Build.MODEL, Build.SOC_MODEL);
        return "HTP 候选数据已采集；这不是 DSP 或真机验收。";
    }
}
