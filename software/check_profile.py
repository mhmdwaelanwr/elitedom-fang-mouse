"""Round-trip host-generated packets through the C++ reference parser."""
from profile import pack, encode
from subprocess import run

def expect(frame, result=None):
    p = run(['build/profile'],input=frame,capture_output=True)
    if result is None:
        assert p.returncode==1 and p.stderr.startswith(b'Rejected'), frame
    else:
        assert p.returncode==0 and p.stdout.decode().strip()==result, (frame,p)

for rate in (125,250,500,1000):
    for cpi in (100,800,12000):
        expect(encode(cpi,rate,3),f'CPI={cpi} RATE={rate} LED=3')
expect(pack(5,b'\x40\x06'),'CPI=1600 RATE=1000 LED=0')
expect(pack(6,b'\x02'),'CPI=800 RATE=1000 LED=2')
good=encode(1600,1000,1)
for i in range(len(good)):
    bad=bytearray(good)
    bad[i]^=1
    expect(bad)
    expect(good[:i])
for invalid in [good+b'extra',bytes(100),pack(3,b''),pack(1,b''),pack(5,b'\x01\x00'),pack(6,b'\x04')]:
    expect(invalid)
print('14 valid and 28 rejected frames passed')
