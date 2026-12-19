"""Screen STEP assembly bodies for appreciable volumetric overlap."""
import cadquery as cq
import sys
from pathlib import Path
import csv
base=Path(__file__).parent
if '--source' in sys.argv:
    from assembly import build_shell, build_internals, parts
    build_shell()
    build_internals()
    bodies=[(name,shape) for name,m,g,shape in parts]
else:
    cad=cq.importers.importStep(str(base/'FANG-V1-A01.step'))
    items=list(csv.DictReader(open(base/'parts.csv')))
    shapes=list(cad.val())
    assert len(shapes)==len(items), (len(shapes),len(items))
    bodies=[(r['part'],s) for r,s in zip(items,shapes)]
bounds=[x.BoundingBox() for name,x in bodies]
print('Size',[(min(getattr(b,a+'min') for b in bounds),max(getattr(b,a+'max') for b in bounds)) for a in 'xyz'],flush=True)
hits=0
for i,(name,shape) in enumerate(bodies):
    assert shape.isValid(), name
    for j in range(i):
        if any(min(getattr(bounds[k],a+'max') for k in [i,j])-max(getattr(bounds[k],a+'min') for k in [i,j])<.001 for a in 'xyz'):
            continue
        common=shape.intersect(bodies[j][1])
        vol=sum(s.Volume() for s in common.Solids())
        if vol>.001:
            hits+=1
            print(name,bodies[j][0],round(vol,5),'mm3',flush=True)
print(len(bodies),'valid items.',hits,'pairs above 0.001 mm3')
if hits: sys.exit(1)
