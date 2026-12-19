// Offline harness for the device-side parser. One binary frame on stdin.
#include "profile.hpp"
#include <cstdio>

int main() {
    std::array<uint8_t, 65> bytes{};
    size_t count = std::fread(bytes.data(), 1, bytes.size(), stdin);
    fang::Profile profile;
    auto status = fang::update(profile, bytes.data(), count);
    if (status != fang::Result::ok) {
        std::fprintf(stderr, "Rejected configuration (%d)\n", static_cast<int>(status));
        return 1;
    }
    std::printf("CPI=%u RATE=%u LED=%u\n", unsigned(profile.cpi),
                unsigned(profile.polling_rate), unsigned(profile.led_mode));
}
