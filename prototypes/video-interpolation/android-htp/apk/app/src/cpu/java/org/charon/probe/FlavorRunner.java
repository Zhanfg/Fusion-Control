package org.charon.probe;
import android.app.Activity;
import java.nio.file.Path;
final class FlavorRunner {
    static String description() { return "CPU 对照版。此包不包含 QNN 或 HTP 运行库。"; }
    static String run(Activity activity, Path fixture, Path session) {
        return "本包不执行 HTP，也不代表 NPU 已通过验证。";
    }
}
