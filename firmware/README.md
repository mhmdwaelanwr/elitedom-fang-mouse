# Configuration protocol A01

The portable C++ parser validates one frame and updates the in-memory profile only after length, integrity and range checks. The executable is an offline test harness. There is no RP2040 firmware image in this revision.

Fields are little-endian. The frame consists of a marker byte 0xF1, a command byte, a 16-bit payload length, the payload and a 16-bit CRC-16/CCITT-FALSE over the preceding bytes. The maximum frame length is 64 bytes.

| Command | Payload |
| --- | --- |
| 0x03 | CPI uint16, polling Hz uint16, LED mode uint8 |
| 0x05 | CPI uint16 |
| 0x06 | LED mode uint8 |

A01 accepts 100 to 12000 CPI in steps of 100, rates of 125, 250, 500 or 1000 Hz and LED indexes 0–3. These are candidate settings. Device discovery, reading, saving, input reports and transport still need implementation and bench tests.
