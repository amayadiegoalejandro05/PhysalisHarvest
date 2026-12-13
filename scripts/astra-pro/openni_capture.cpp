#include <OpenNI.h>
#include <chrono>
#include <cmath>
#include <iomanip>
#include <cstdint>
#include <filesystem>
#include <fstream>
#include <iostream>
#include <string>
using namespace openni;

int main(int argc, char** argv) {
    if (argc != 4) return 2;
    const bool ir = std::string(argv[1]) == "ir";
    const bool native = std::string(argv[1]) == "depth-native";
    const auto output = std::filesystem::path(argv[2]);
    const int count = std::stoi(argv[3]);
    if (OpenNI::initialize() != STATUS_OK) return 1;
    std::cout << std::unitbuf;
    auto failure = [](const char* step) {
        std::cerr << step << ": " << OpenNI::getExtendedError() << '\n';
        return 1;
    };
    Array<DeviceInfo> devices;
    OpenNI::enumerateDevices(&devices);
    const char* uri = nullptr;
    for (int i = 0; i < devices.getSize(); ++i) {
        if (devices[i].getUsbVendorId() == 0x2bc5 && devices[i].getUsbProductId() == 0x0403)
            uri = devices[i].getUri();
    }
    Device device;
    if (!uri || device.open(uri) != STATUS_OK) return failure("Abrir USB 2bc5:0403");
    const auto version = OpenNI::getVersion();
    std::cout << "OpenNI " << version.major << '.' << version.minor << '.'
              << version.maintenance << '.' << version.build << '\n';
    const bool registration = device.isImageRegistrationModeSupported(IMAGE_REGISTRATION_DEPTH_TO_COLOR);
    std::cout << "OpenNI COLOR sensor=" << device.hasSensor(SENSOR_COLOR)
              << " registro Depth→RGB anunciado=" << registration << '\n';
    const auto sensor_type = ir ? SENSOR_IR : SENSOR_DEPTH;
    const auto* sensor = device.getSensorInfo(sensor_type);
    if (!sensor) return failure("Consultar sensor");
    const auto& modes = sensor->getSupportedVideoModes();
    VideoMode chosen;
    int score = -1;
    for (int i = 0; i < modes.getSize(); ++i) {
        const auto& mode = modes[i];
        std::cout << "Modo " << mode.getResolutionX() << 'x' << mode.getResolutionY()
                  << '@' << mode.getFps() << " formato=" << mode.getPixelFormat() << '\n';
        const bool format = mode.getPixelFormat() == (ir ? PIXEL_FORMAT_GRAY16 : PIXEL_FORMAT_DEPTH_1_MM);
        const int preference = (format ? 4 : 0) + (mode.getFps() == 30 ? 2 : 0)
                               + (mode.getResolutionX() == 640 ? 1 : 0);
        if (preference > score) { chosen = mode; score = preference; }
    }
    if (score < 4) return failure("Buscar formato de 16 bits");
    VideoStream stream;
    if (stream.create(device, sensor_type) != STATUS_OK || stream.setVideoMode(chosen) != STATUS_OK ||
        stream.start() != STATUS_OK) return failure("Iniciar flujo");
    std::cout << "Activo " << chosen.getResolutionX() << 'x' << chosen.getResolutionY() << '@'
              << chosen.getFps() << " formato=" << chosen.getPixelFormat() << '\n';
    if (!ir && count != 0) {
        const auto width = chosen.getResolutionX();
        const auto height = chosen.getResolutionY();
        float x0, y0, z0, x1, y1, z1;
        if (CoordinateConverter::convertDepthToWorld(stream, 0, 0, 1000, &x0, &y0, &z0) != STATUS_OK ||
            CoordinateConverter::convertDepthToWorld(stream, width - 1, height - 1, 1000, &x1, &y1, &z1) != STATUS_OK)
            return failure("Consultar intrínsecos depth");
        const double dx = x1 - x0, dy = y0 - y1;
        if (!(dx > 0 && dy > 0 && z0 > 0)) return failure("Intrínsecos depth inválidos");
        const double fx = (width - 1) * z0 / dx, fy = (height - 1) * z0 / dy;
        std::ofstream k(output / "intrinsecos-depth.txt");
        k << std::setprecision(12) << fx << ' ' << fy << ' ' << -x0 * fx / z0 << ' ' << y0 * fy / z0 << '\n';
    }
    if (count == 0) {
        if (registration) {
            const auto status = device.setImageRegistrationMode(IMAGE_REGISTRATION_DEPTH_TO_COLOR);
            std::cout << "Activación con Depth iniciado status=" << status
                      << " estado_real=" << device.getImageRegistrationMode() << '\n';
            if (status != STATUS_OK) std::cout << OpenNI::getExtendedError() << '\n';
        }
        stream.stop(); stream.destroy(); device.close(); OpenNI::shutdown();
        return 0;
    }
    if (native && (!registration ||
        device.setImageRegistrationMode(IMAGE_REGISTRATION_DEPTH_TO_COLOR) != STATUS_OK ||
        device.getImageRegistrationMode() != IMAGE_REGISTRATION_DEPTH_TO_COLOR))
        return failure("Activar registro nativo Depth a RGB");
    if (native) std::cout << "Registro nativo Depth a RGB activado\n";
    auto name = ir ? "ir" : "depth";
    std::ofstream csv(output / (std::string(name) + ".csv"));
    csv << std::unitbuf;
    csv << "attempt,frame_index,sensor_us,host_monotonic_ns,nonzero,total,min_nonzero,max_value,status\n";
    VideoStream* streams[] = {&stream};
    VideoFrameRef frame;
    for (int attempt = 0; count < 0 || attempt < count; ++attempt) {
        int ready;
        auto status = OpenNI::waitForAnyStream(streams, 1, &ready, 2500);
        if (status == STATUS_OK) status = stream.readFrame(&frame);
        if (status != STATUS_OK || !frame.isValid()) {
            csv << attempt << ",,,,,,,," << (status == STATUS_OK ? -1 : status) << '\n';
            continue;
        }
        const auto ns = std::chrono::duration_cast<std::chrono::nanoseconds>(
            std::chrono::steady_clock::now().time_since_epoch()).count();
        auto write_frame = [&](const std::filesystem::path& path) {
            std::ofstream out(path, std::ios::binary);
            for (int y = 0; y < frame.getHeight(); ++y) {
                auto row = static_cast<const char*>(frame.getData()) + y * frame.getStrideInBytes();
                out.write(row, frame.getWidth() * sizeof(uint16_t));
            }
        };
        long nonzero = 0;
        unsigned min = 65535, max = 0;
        for (int y = 0; y < frame.getHeight(); ++y) {
            auto row = static_cast<const char*>(frame.getData()) + y * frame.getStrideInBytes();
            auto samples = reinterpret_cast<const uint16_t*>(row);
            for (int x = 0; x < frame.getWidth(); ++x) {
                unsigned value = samples[x];
                if (value) { ++nonzero; if (value < min) min = value; }
                if (value > max) max = value;
            }
        }
        csv << attempt << ',' << frame.getFrameIndex() << ',' << frame.getTimestamp() << ',' << ns
            << ',' << nonzero << ',' << frame.getWidth() * frame.getHeight() << ',' << (nonzero ? min : 0)
            << ',' << max << ",0\n";
        if (attempt == 30 || attempt == count / 2 || attempt == count - 2)
            write_frame(output / (std::string(name) + "-" + std::to_string(attempt) + ".u16le"));
        if (!ir && attempt % 2 == 0) {
            const auto temp = output / ".preview-depth.tmp";
            write_frame(temp);
            std::filesystem::rename(temp, output / ".preview-depth.u16le");
        }
    }
    stream.stop(); stream.destroy(); device.close(); OpenNI::shutdown();
}
