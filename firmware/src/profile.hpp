#pragma once
#include <array>
#include <cstddef>
#include <cstdint>

namespace fang {
struct Profile {
    uint16_t cpi = 800;
    uint16_t polling_rate = 1000;
    uint8_t led_mode = 0;
};
enum class Result { ok, bad_length, bad_frame, bad_crc, unsupported, bad_value };

inline uint16_t check(const uint8_t* data, size_t n) {
    uint16_t value = 0xffff;
    for (size_t i = 0; i < n; ++i) {
        value ^= uint16_t(data[i]) << 8;
        for (int b = 0; b < 8; ++b)
            value = (value & 0x8000) ? (value << 1) ^ 0x1021 : value << 1;
    }
    return value;
}

inline uint16_t word(const uint8_t* in) {
    return uint16_t(in[0] | (uint16_t(in[1]) << 8));
}

inline Result update(Profile& current, const uint8_t* packet, size_t size) {
    if (!packet || size < 6 || size > 64) return Result::bad_length;
    if (packet[0] != 0xf1) return Result::bad_frame;
    if (word(packet + 2) != size - 6) return Result::bad_length;
    if (check(packet, size - 2) != word(packet + size - 2)) return Result::bad_crc;
    Profile next = current;
    switch (packet[1]) {
        case 3:
            if (size != 11) return Result::bad_length;
            next = {word(packet + 4), word(packet + 6), packet[8]};
            break;
        case 5:
            if (size != 8) return Result::bad_length;
            next.cpi = word(packet + 4);
            break;
        case 6:
            if (size != 7) return Result::bad_length;
            next.led_mode = packet[4];
            break;
        default:
            return Result::unsupported;
    }
    const auto rate = next.polling_rate;
    if (next.cpi < 100 || next.cpi > 12000 || next.cpi % 100 ||
        (rate != 125 && rate != 250 && rate != 500 && rate != 1000) ||
        next.led_mode > 3) return Result::bad_value;
    current = next;
    return Result::ok;
}
} // namespace fang
