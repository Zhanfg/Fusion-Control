package org.charon.probe;

import ai.onnxruntime.OnnxJavaType;
import ai.onnxruntime.OnnxTensor;
import ai.onnxruntime.OrtEnvironment;
import ai.onnxruntime.OrtEpDevice;
import ai.onnxruntime.OrtHardwareDevice.OrtHardwareDeviceType;
import ai.onnxruntime.OrtSession;
import java.io.IOException;
import java.nio.ByteBuffer;
import java.nio.file.Files;
import java.nio.file.Path;
import java.security.MessageDigest;
import java.util.ArrayList;
import java.util.Arrays;
import java.util.List;
import java.util.Map;

/** Experimental Android-side runner. A capture is not device/HTP attestation. */
public final class HtpAdmission {
    private static final String QNN = "QNNExecutionProvider";
    private static final String MODEL_SHA = "c12b65892fd48cb0e8a8d1e39425db890c60fe0fd3bddb7959f99900b7b813bf";
    private static final long[] X = {1, 2, 8, 8};
    private static final long[] Y = {1, 2, 6, 6};
    private static final String[][] CASES = {
        {"texture", "68cb760e40d30574538609e878066a46f77af56b3ae43a50283261d2c31fe773",
                    "8423d5af720cd9259e482e85ec456e293d6d5f36cda4e485b418f2e9e0341411"},
        {"edges", "fdf4779a1260f1fe251de5adf05e64cc9e28d1cdaa56999e020a220338292ebb",
                  "10a2b601e5e6d05dbf6cf0993fdbe7570b4c10c6438b799c1fb518c487131d6d"}
    };

    private HtpAdmission() {}

    private static byte[] fixture(Path file, int bytes, String pin) throws Exception {
        byte[] data;
        try (var in = Files.newInputStream(file)) {
            data = in.readNBytes(bytes + 1);
        }
        StringBuilder sum = new StringBuilder();
        for (byte n : MessageDigest.getInstance("SHA-256").digest(data)) {
            int v = n & 0xff;
            sum.append(Character.forDigit(v >>> 4, 16)).append(Character.forDigit(v & 15, 16));
        }
        if (data.length != bytes || !sum.toString().equals(pin)) {
            throw new IOException("Fixture does not match the reviewed original: " + file.getFileName());
        }
        return data;
    }

    /**
     * Android app must supply its own nativeLibraryDir and private result path, plus
     * unmodified Build.MODEL and Build.SOC_MODEL. No alternative loader or CPU path.
     * Compile-target/trace presence alone does not prove a v79 DSP actually ran.
     */
    public static synchronized void capture(Path nativeLibraryDir, Path fixtureDir, Path output,
                                              String model, String socModel) throws Exception {
        String arch = System.getProperty("os.arch", "");
        if ((!arch.equals("aarch64") && !arch.equals("arm64")) ||
                !"Android Runtime".equals(System.getProperty("java.runtime.name", "")) ||
                !"PJZ110".equals(model) || !"SM8750".equals(socModel)) {
            throw new IllegalStateException("Requires stock-reported PJZ110 / SM8750 on Android arm64");
        }
        byte[] graph = fixture(fixtureDir.resolve("probe.onnx"), 513, MODEL_SHA);
        byte[][] inputs = new byte[CASES.length][];
        byte[][] expected = new byte[CASES.length][];
        for (int i = 0; i < CASES.length; i++) {
            inputs[i] = fixture(fixtureDir.resolve(CASES[i][0] + ".input.u8"), 128, CASES[i][1]);
            expected[i] = fixture(fixtureDir.resolve(CASES[i][0] + ".expected.u8"), 72, CASES[i][2]);
        }
        Path libs = nativeLibraryDir.toRealPath();
        Path plugin = libs.resolve("libonnxruntime_providers_qnn.so");
        for (Path p : List.of(plugin, libs.resolve("libQnnHtp.so"),
                libs.resolve("libQnnHtpV79Stub.so"), libs.resolve("libQnnHtpV79Skel.so"))) {
            if (!Files.isRegularFile(p) || !p.toRealPath().equals(p)) {
                throw new IOException("Missing installed runtime component: " + p.getFileName());
            }
        }

        OrtEnvironment env = OrtEnvironment.getEnvironment();
        if (!"1.30.0".equals(env.getVersion())) {
            throw new IllegalStateException("Requires exact ORT Android 1.30.0");
        }
        Path evidence = Files.createDirectory(output).toRealPath();
        Path qnnTrace = evidence.resolve("qnn-profile.csv");
        Path ortTrace;
        env.registerExecutionProviderLibrary(QNN, plugin.toString());
        try (OrtSession.SessionOptions options = new OrtSession.SessionOptions()) {
            List<OrtEpDevice> devices = new ArrayList<>();
            for (OrtEpDevice device : env.getEpDevices()) {
                if (QNN.equals(device.getEpName()) && device.getDevice().getType() == OrtHardwareDeviceType.NPU) {
                    devices.add(device);
                }
            }
            if (devices.size() != 1) throw new IllegalStateException("No unique QNN NPU device");
            options.addConfigEntry("session.disable_cpu_ep_fallback", "1");
            options.setIntraOpNumThreads(1);
            options.setInterOpNumThreads(1);
            options.enableProfiling(evidence.resolve("ort-profile").toString());
            options.addExecutionProvider(devices, Map.of(
                "backend_type", "htp", "soc_model", "69", "htp_arch", "79",
                "offload_graph_io_quantization", "0", "profiling_level", "detailed",
                "profiling_file_path", qnnTrace.toString()));
            try (OrtSession session = env.createSession(graph, options)) {
                for (int i = 0; i < CASES.length; i++) {
                    ByteBuffer buffer = ByteBuffer.allocateDirect(inputs[i].length);
                    buffer.put(inputs[i]).flip();
                    try (OnnxTensor input = OnnxTensor.createTensor(env, buffer, X, OnnxJavaType.UINT8);
                         OrtSession.Result result = session.run(Map.of("x", input))) {
                        var resultValue = result.get("y").orElseThrow();
                        if (!(resultValue instanceof OnnxTensor)) throw new IOException("Unexpected output type");
                        OnnxTensor tensor = (OnnxTensor) resultValue;
                        if (tensor.getInfo().type != OnnxJavaType.UINT8 ||
                                !Arrays.equals(tensor.getInfo().getShape(), Y)) {
                            throw new IOException("Unexpected output dtype or shape");
                        }
                        ByteBuffer bytes = tensor.getByteBuffer();
                        if (bytes == null || bytes.remaining() != expected[i].length) {
                            throw new IOException("Unexpected output size");
                        }
                        byte[] observed = new byte[bytes.remaining()];
                        bytes.get(observed);
                        Files.write(evidence.resolve(CASES[i][0] + ".observed.u8"), observed);
                        if (!Arrays.equals(observed, expected[i])) throw new IOException("Unexpected output numerics");
                    }
                }
                ortTrace = Path.of(session.endProfiling()).toRealPath();
            }
        } finally {
            env.unregisterExecutionProviderLibrary(QNN);
        }
        if (!evidence.equals(ortTrace.getParent()) || !Files.isRegularFile(ortTrace) || Files.size(ortTrace) == 0 ||
                !Files.isRegularFile(qnnTrace) || Files.size(qnnTrace) == 0) {
            throw new IOException("Required provider traces unavailable");
        }
        Files.write(evidence.resolve("capture.txt"),
                ("scope=unattested HTP candidate capture\n"
                + "model=PJZ110\nsoc=SM8750\nrequested_htp_arch=79\nort=1.30.0\n"
                + "cpu_fallback=disabled\nrequires_external_trace_review=true\n").getBytes(java.nio.charset.StandardCharsets.UTF_8));
    }
}
