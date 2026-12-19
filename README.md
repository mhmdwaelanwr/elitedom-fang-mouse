# ELITEDOM FANG V1

A wired gaming mouse concept, revision A01. The mechanical assembly drives an original 22-second vertical product film. The mouse opens into 20 independently animated groups, then closes around the controller board.

[Watch or download the 1080p film](deliverables/ELITEDOM-FANG-V1.mp4) · [Cover image](deliverables/FANG-V1-Cover.jpg)

![Drawing, exploded view and assembled mouse from the film](docs/film.jpg)

## Open the design

| File | Use |
| --- | --- |
| [Dimensioned drawing](mechanical/FANG-V1-A01.dxf) | A3 model-space arrangement, 1 unit = 1 mm, 11 dimensions |
| [3D AutoCAD exchange](mechanical/FANG-V1-3D.dxf) | 20 movable blocks with 102 meshes on separate group layers |
| [STEP assembly](mechanical/FANG-V1-A01.step) | Named solid parts for mechanical review |
| [Part index](mechanical/parts.csv) | Animation groups and bounding boxes in millimetres |
| [Inspection record](docs/A01.md) | Checks, limits and next prototype tests |

Open the drawing in a DXF-capable CAD application. In AutoCAD, use Zoom Extents and a shaded visual style for the 3D file. Use the layer manager to isolate the wheel, triggers or electronics. In the 2D file, measure in model space at 1:1. The source geometry is in [form.py](mechanical/form.py) and [assembly.py](mechanical/assembly.py).

## Rebuild

The build was tested on Linux with Python 3.12, GNU Make, g++ with OpenMP, Cairo, FFmpeg with libx264, Space Grotesk Bold and DejaVu Sans Mono. Use a fresh working copy when regenerating the tracked CAD exports.

```sh
python -m pip install -r requirements.txt
make protocol
make cad
make check
make film
```

The film renders at 1620 × 2880 before downsampling to 1080 × 1920 at 30 fps. The [scene](film/scene.h) sets camera motion and exploded positions. The [titles](film/titles.h) use curves read back from the DXF. The [score](film/score.py) synthesizes each note, impact and wheel click at 48 kHz. FFmpeg produces `deliverables/ELITEDOM-FANG-V1.mp4`. The soundtrack uses no recorded music or samples.

## Engineering scope

The 118 × 62 × 38 mm envelope, USB-C connector, wheel and proposed RP2040 / PMW3360 package locations are for fit studies. The controller board and its rendered traces are illustrative. The electronics need component footprints, schematics, layout and hardware tests. Optical alignment, switch travel, weight and polling performance remain unmeasured. No battery is specified for V1.

[Profile tools](software/README.md) exercise configuration packets offline. Hardware USB, SPI, flash storage and a desktop control interface remain future work. Review [the prototype plan](docs/VALIDATION_PLAN.md) before ordering parts.

## References

- [DIY Gaming Mouse](https://github.com/wareya/DIY-Gaming-Mouse)
- [RP2040 + PMW3360](https://github.com/jfedor2/rp2040-pmw3360)
- [PMW3360 breakout](https://github.com/siderakb/pmw3360-pcb)

## License

The project baseline lists CERN-OHL-S-2.0 for hardware and Apache-2.0 for firmware and software. ELITEDOM branding is reserved. Confirm rights to the film and brand assets before third-party distribution.
