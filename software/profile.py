"""Encode a candidate FANG profile. Binary on stdout for offline protocol checks."""
import argparse
import binascii
import struct
import sys

def pack(cmd, data):
    frame = struct.pack('<BBH', 0xf1, cmd, len(data)) + data
    return frame + struct.pack('<H', binascii.crc_hqx(frame, 0xffff))

def encode(cpi, rate, led):
    if cpi not in range(100,12001,100) or rate not in (125,250,500,1000) or led not in range(4):
        raise ValueError('Use 100 to 12000 CPI in steps of 100, 125/250/500/1000 Hz and LED 0 to 3.')
    return pack(3, struct.pack('<HHB', cpi, rate, led))

if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--cpi', type=int, default=800)
    p.add_argument('--rate', type=int, default=1000)
    p.add_argument('--led', type=int, default=0)
    p.add_argument('--hex', action='store_true', help='Print hex for inspection')
    args = p.parse_args()
    try:
        packet = encode(args.cpi, args.rate, args.led)
    except ValueError as exc:
        p.error(str(exc))
    if args.hex:
        print(packet.hex(' '))
    else:
        sys.stdout.buffer.write(packet)
