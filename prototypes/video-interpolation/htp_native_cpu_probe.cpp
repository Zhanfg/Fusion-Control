// Original native CPU control for the Charon fixed UINT8 admission fixture.
#include <onnxruntime_cxx_api.h>

#include <array>
#include <cstdint>
#include <filesystem>
#include <fstream>
#include <iostream>
#include <stdexcept>
#include <string>
#include <vector>

#include "probe_fixture.h"

namespace fs = std::filesystem;
constexpr std::array<int64_t, 4> kInputShape{1, 2, 8, 8};
constexpr std::array<int64_t, 4> kOutputShape{1, 2, 6, 6};

int main(int argc, char** argv) {
    if (argc != 2) {
        std::cerr << "usage: charon-native-cpu-probe <new-evidence-directory>\n";
        return 2;
    }
    try {
        const std::string version = OrtGetApiBase()->GetVersionString();
        if (version != "1.23.2") throw std::runtime_error("expected ONNX Runtime 1.23.2");
        const auto dir = fs::absolute(argv[1]);
        if (!fs::create_directory(dir)) throw std::runtime_error("evidence directory already exists");
        Ort::Env env(ORT_LOGGING_LEVEL_WARNING, "charon-native-cpu");
        Ort::SessionOptions opts;
        opts.SetIntraOpNumThreads(1).SetInterOpNumThreads(1);
        const auto profile_prefix = (dir / "ort-profile").string();
        opts.EnableProfiling(profile_prefix.c_str());
        Ort::Session session(env, probe_model.data(), probe_model.size(), opts);
        auto mem = Ort::MemoryInfo::CreateCpu(OrtArenaAllocator, OrtMemTypeDefault);
        const char* x[] = {"x"};
        const char* y[] = {"y"};
        bool exact = true;
        auto run = [&](const std::string& name, std::array<uint8_t, 128> input,
                       const std::array<uint8_t, 72>& expected) {
            auto input_tensor = Ort::Value::CreateTensor<uint8_t>(
                mem, input.data(), input.size(), kInputShape.data(), kInputShape.size());
            auto result = session.Run(Ort::RunOptions{nullptr}, x, &input_tensor, 1, y, 1);
            const auto info = result.at(0).GetTensorTypeAndShapeInfo();
            if (info.GetElementType() != ONNX_TENSOR_ELEMENT_DATA_TYPE_UINT8 ||
                info.GetShape() != std::vector<int64_t>(kOutputShape.begin(), kOutputShape.end())) {
                throw std::runtime_error("unexpected output shape or dtype");
            }
            const auto* bytes = result.at(0).GetTensorData<uint8_t>();
            std::ofstream f(dir / (name + ".observed.u8"), std::ios::binary);
            f.exceptions(std::ios::badbit | std::ios::failbit);
            f.write(reinterpret_cast<const char*>(bytes), expected.size());
            f.close();
            size_t errors = 0;
            for (size_t i = 0; i < expected.size(); ++i) errors += bytes[i] != expected[i];
            exact &= errors == 0;
            std::cout << name << " mismatches=" << errors << "\n";
        };
        run("texture", probe_texture_input, probe_texture_expected);
        run("edges", probe_edges_input, probe_edges_expected);
        Ort::AllocatorWithDefaultOptions allocator;
        const auto profile = session.EndProfilingAllocated(allocator);
        if (!profile || !fs::is_regular_file(profile.get()) || fs::file_size(profile.get()) == 0)
            throw std::runtime_error("no ORT CPU trace");
        return exact ? 0 : 1;
    } catch (const std::exception& e) {
        std::cerr << "native CPU control failed: " << e.what() << "\n";
        return 1;
    }
}
