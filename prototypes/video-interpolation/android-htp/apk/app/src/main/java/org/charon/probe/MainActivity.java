package org.charon.probe;

import android.app.Activity;
import android.os.Bundle;
import android.widget.Button;
import android.widget.LinearLayout;
import android.widget.ScrollView;
import android.widget.TextView;
import java.nio.file.Files;
import java.nio.file.Path;
import java.nio.file.StandardCopyOption;
import java.util.List;
import java.util.concurrent.ExecutorService;
import java.util.concurrent.Executors;

public final class MainActivity extends Activity {
    private static final List<String> ASSETS = List.of(
        "probe.onnx", "texture.input.u8", "texture.expected.u8", "edges.input.u8", "edges.expected.u8");
    private final ExecutorService worker = Executors.newSingleThreadExecutor();
    private TextView display;
    private Button run;

    @Override public void onCreate(Bundle state) {
        super.onCreate(state);
        var box = new LinearLayout(this);
        box.setOrientation(LinearLayout.VERTICAL);
        int padding = (int)(20 * getResources().getDisplayMetrics().density);
        box.setPadding(padding, padding, padding, padding);
        var title = new TextView(this);
        title.setText("Charon 本地推理探针");
        title.setTextSize(24);
        box.addView(title);
        display = new TextView(this);
        display.setText(FlavorRunner.description());
        box.addView(display);
        run = new Button(this);
        run.setText("运行对照");
        run.setOnClickListener(v -> startProbe());
        box.addView(run);
        ScrollView scroll = new ScrollView(this);
        scroll.addView(box);
        setContentView(scroll);
    }

    private void startProbe() {
        run.setEnabled(false);
        display.setText("运行中。只使用随包的原始测试样本，不读取视频或其它文件。");
        worker.execute(() -> {
            String text;
            try {
                Path session = Files.createTempDirectory(getFilesDir().toPath(), "admission-");
                Path fixture = Files.createDirectory(session.resolve("fixture"));
                for (String name : ASSETS) {
                    try (var in = getAssets().open(name)) {
                        Files.copy(in, fixture.resolve(name), StandardCopyOption.REPLACE_EXISTING);
                    }
                }
                CpuControl.run(fixture, session.resolve("cpu"));
                try {
                    text = "CPU 对照通过（两组共 144 字节一致）。\n" + FlavorRunner.run(this, fixture, session);
                } catch (Exception | LinkageError error) {
                    text = "CPU 对照通过；HTP 未通过或不可用。\n" + error.getClass().getSimpleName()
                        + ": " + error.getMessage();
                }
                text += "\n结果保存在应用内部，不会上传。";
            } catch (Exception | LinkageError failure) {
                text = "对照失败：" + failure.getClass().getSimpleName() + ": " + failure.getMessage();
            }
            String report = text;
            runOnUiThread(() -> {
                if (isDestroyed()) return;
                display.setText(report);
                run.setEnabled(true);
            });
        });
    }

    @Override protected void onDestroy() {
        worker.shutdown();
        super.onDestroy();
    }
}
