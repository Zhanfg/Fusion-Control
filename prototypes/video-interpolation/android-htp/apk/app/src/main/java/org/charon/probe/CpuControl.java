package org.charon.probe;

import ai.onnxruntime.OnnxJavaType;
import ai.onnxruntime.OnnxTensor;
import ai.onnxruntime.OrtEnvironment;
import ai.onnxruntime.OrtSession;
import java.io.IOException;
import java.nio.ByteBuffer;
import java.nio.file.Files;
import java.nio.file.Path;
import java.security.MessageDigest;
import java.util.Arrays;
import java.util.Map;
import org.json.JSONArray;

final class CpuControl {
    static byte[] pinned(Path file, int size, String sha) throws Exception {
        byte[] bytes;
        try (var in = Files.newInputStream(file)) { bytes = in.readNBytes(size + 1); }
        byte[] digest = MessageDigest.getInstance("SHA-256").digest(bytes);
        var hex = new StringBuilder();
        for (byte b : digest) {
            hex.append(Character.forDigit((b & 255) >>> 4, 16)).append(Character.forDigit(b & 15, 16));
        }
        if (bytes.length != size || !sha.contentEquals(hex)) throw new IOException("样本校验失败。");
        return bytes;
    }

    static void run(Path fixture, Path out) throws Exception {
        var env = OrtEnvironment.getEnvironment();
        if (!"1.30.0".equals(env.getVersion())) throw new IOException("运行时版本不是已固定的 ORT 1.30.0。");
        var graph = pinned(fixture.resolve("probe.onnx"), 513,
            "c12b65892fd48cb0e8a8d1e39425db890c60fe0fd3bddb7959f99900b7b813bf");
        String[][] cases = {
            {"texture","68cb760e40d30574538609e878066a46f77af56b3ae43a50283261d2c31fe773",
                       "8423d5af720cd9259e482e85ec456e293d6d5f36cda4e485b418f2e9e0341411"},
            {"edges","fdf4779a1260f1fe251de5adf05e64cc9e28d1cdaa56999e020a220338292ebb",
                     "10a2b601e5e6d05dbf6cf0993fdbe7570b4c10c6438b799c1fb518c487131d6d"}
        };
        Path root = Files.createDirectory(out).toRealPath();
        Path trace;
        try (var options = new OrtSession.SessionOptions()) {
            options.setIntraOpNumThreads(1);
            options.setInterOpNumThreads(1);
            options.enableProfiling(root.resolve("ort-profile").toString());
            try (var session = env.createSession(graph, options)) {
                for (String[] row : cases) {
                    byte[] in = pinned(fixture.resolve(row[0] + ".input.u8"), 128, row[1]);
                    byte[] expected = pinned(fixture.resolve(row[0] + ".expected.u8"), 72, row[2]);
                    ByteBuffer input = ByteBuffer.allocateDirect(in.length);
                    input.put(in).flip();
                    try (var x = OnnxTensor.createTensor(env, input, new long[]{1,2,8,8}, OnnxJavaType.UINT8);
                         var result = session.run(Map.of("x", x))) {
                        var y = (OnnxTensor)result.get("y").orElseThrow();
                        if (y.getInfo().type != OnnxJavaType.UINT8 ||
                                !Arrays.equals(y.getInfo().getShape(), new long[]{1,2,6,6}))
                            throw new IOException("输出类型或形状不符。");
                        var got = y.getByteBuffer();
                        if (got == null || got.remaining() != expected.length) throw new IOException("输出大小不符。");
                        byte[] data = new byte[expected.length];
                        got.get(data);
                        Files.write(root.resolve(row[0]+".observed.u8"),data);
                        if (!Arrays.equals(data,expected)) throw new IOException("CPU 输出与预期不一致。");
                    }
                }
                trace = Path.of(session.endProfiling()).toRealPath();
            }
        }
        if (!trace.getParent().equals(root) || Files.size(trace) <= 0 || Files.size(trace) > (1 << 20))
            throw new IOException("没有可核对的 CPU 执行记录。");
        byte[] profile;
        try (var in = Files.newInputStream(trace)) { profile = in.readNBytes((1 << 20) + 1); }
        if (profile.length == 0 || profile.length > (1 << 20))
            throw new IOException("CPU 执行记录超出大小限制。");
        var events = new JSONArray(new String(profile, java.nio.charset.StandardCharsets.UTF_8));
        int kernels = 0;
        for (int i = 0; i < events.length(); i++) {
            var event = events.getJSONObject(i);
            if (!"Node".equals(event.optString("cat")) || !event.optString("name").endsWith("_kernel_time")) continue;
            if (!"CPUExecutionProvider".equals(event.getJSONObject("args").optString("provider")))
                throw new IOException("执行记录不是纯 CPU。");
            kernels++;
        }
        if (kernels == 0) throw new IOException("记录里没有 CPU 内核事件。");
    }
}
