# Electronics engineering brief

## Block diagram

`USB-C receptacle -> ESD protection -> RP2040 -> USB HID`

`RP2040 SPI0 -> PMW3360 sensor`

`RP2040 GPIO -> 6 buttons + wheel encoder`

## Critical rules

1. Keep the PMW3360, lens, and sensor aperture on one rigid optical datum. Do not place copper, vias, or LEDs inside the manufacturer-recommended optical keepout.
2. Verify sensor core and I/O voltages separately against the selected part or breakout. Do not connect the bare PMW3360 core directly to 3.3 V. Review the [breakout reference](https://github.com/siderakb/pmw3360-pcb) and verify the regulator and lens before powering hardware.
3. Put USB ESD protection beside the USB-C connector, before the MCU traces.
4. Route SPI short and ground-referenced. Validate with the actual sensor breakout before committing the PCB.
5. The shell datum, PCB datum, lens datum, and wheel axle must be dimensioned from the same coordinate system.

## Proposed pin map

| Function | RP2040 pin |
|---|---:|
| PMW3360 SCLK | GP2 |
| PMW3360 MOSI | GP3 |
| PMW3360 MISO | GP4 |
| PMW3360 NCS | GP5 |
| PMW3360 MOTION | GP6 |
| Left / right click | GP7 / GP8 |
| Middle click | GP9 |
| Side buttons | GP10 / GP11 |
| DPI button | GP12 |
| Wheel A / B | GP13 / GP14 |
| RGB status LED | GP15 |

The exact pin assignment is provisional until the chosen RP2040 module, USB connector, and sensor footprint are locked.
