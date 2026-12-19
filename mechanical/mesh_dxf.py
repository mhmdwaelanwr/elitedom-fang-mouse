"""Export the exact animation geometry as discrete AutoCAD block references."""
from pathlib import Path
import struct
import numpy as np
import ezdxf
from ezdxf import units
from ezdxf.colors import rgb2int

root=Path(__file__).resolve().parents[1]
file=root/'mechanical'/'FANG-V1-3D.dxf'
names=['Palm','Left-trigger','Right-trigger','Left-grip','Right-grip',
       'Base','Glides','Thumb-rear','Thumb-front','DPI','Controller',
       'Bolt-RL','Bolt-RR','Bolt-FL','Bolt-FR','Switch-L','Switch-R',
       'Encoder','Optics','Wheel']
paints=['444d59','292f38','111419','646f7e','0de7f4','aeb8c0','1d3338','e4ac61',
        'e5e8ee','156578','0b0e14','27262a','1a2327','d3bc8c','75828e','39434e']
d=ezdxf.new('R2013',units=units.MM)
d.header['$MEASUREMENT']=1
m=d.modelspace()
blocks=[]
for i,name in enumerate(names):
    key=f'FG-{i+1:02d}-{name}'
    d.layers.add(key,color=7)
    blocks.append(d.blocks.new(name=key))
    m.add_blockref(key,(0,0,0),dxfattribs={'layer':key})
faces=0
with (root/'build'/'fang.bin').open('rb') as f:
    count,=struct.unpack('<I',f.read(4))
    for _ in range(count):
        mat,group,nv,nt=struct.unpack('<4I',f.read(16))
        pos=np.fromfile(f,dtype='<f4',count=6*nv).reshape(nv,6)[:,:3]
        idx=np.fromfile(f,dtype='<i4',count=3*nt).reshape(nt,3)
        # Rejoin coincident seams where surface normals differ.
        verts,remap=np.unique(pos.round(5),axis=0,return_inverse=True)
        tri=remap[idx]
        good=np.all(tri!=np.roll(tri,1,axis=1),axis=1)
        layer=blocks[group-1]
        obj=layer.add_mesh(dxfattribs={'true_color':rgb2int(bytes.fromhex(paints[mat])),'subdivision_levels':0})
        with obj.edit_data() as data:
            data.vertices=verts.astype('float64').tolist()
            data.faces=tri[good].tolist()
        faces+=int(good.sum())
v=d.set_modelspace_vport(164)
v.dxf.target=(0,0,18)
v.dxf.direction=(-.65,-.86,.78)
d.header['$EXTMIN']=(-32,-59,0)
d.header['$EXTMAX']=(32,59,39)
d.saveas(file)
del d
doc=ezdxf.readfile(file)
audit=doc.audit()
refs=doc.modelspace().query('INSERT')
meshes=[obj for ref in refs for obj in doc.blocks.get(ref.dxf.name).query('MESH')]
print('blocks',len(refs),'meshes',len(meshes),'faces',faces,'mm',doc.units==4,'errors',len(audit.errors),'fixes',len(audit.fixes))
assert len(refs)==20 and len(meshes)==count and not audit.errors and not audit.fixes
assert sum(len(o.faces) for o in meshes)==faces and doc.units==4
