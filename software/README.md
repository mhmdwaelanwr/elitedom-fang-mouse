# FANG profile encoder

Run from the repository root. The Python encoder creates a binary configuration frame and the C++ harness prints the decoded settings. Neither accesses USB devices.

```sh
make protocol
python software/profile.py --cpi 1600 --rate 1000 --led 2 --hex
python software/profile.py --cpi 1600 --rate 1000 --led 2 | build/profile
```

The second command prints a frame as hex. The last command returns `CPI=1600 RATE=1000 LED=2`. The test includes malformed lengths, unsupported commands, damaged frames and invalid values.
