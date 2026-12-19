"""Build the industrial-design study, multi-body STEP and render meshes."""
import sys, csv, struct, time
from pathlib import Path
import cadquery as cq
from OCP.BRepOffsetAPI import BRepOffsetAPI_ThruSections
from OCP.BRep import BRep_Tool
from OCP.TopLoc import TopLoc_Location
from OCP.TopAbs import TopAbs_REVERSED
from OCP.BRepMesh import BRepMesh_IncrementalMesh
from form import STATIONS, section, gap, top, SCREWS, BOARD, WHEEL_Y, WHEEL_Z, WHEEL_R
import numpy as np

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'build'
OUT.mkdir(exist_ok=True)
CAD=ROOT/'mechanical'
MATERIALS=['282d34','13161c','080a0f','414852','0de7f4','aeb8c0','111e23','e4ac61',
           'e5e8ee','156578','0b0e14','27262a','1a2327','d3bc8c','75828e','39434e']
parts=[]
def add(name,mat,group,shape):
    if isinstance(shape,cq.Workplane):
        shape=shape.val()
    if not shape.isValid() or not shape.Solids():
        raise ValueError('Invalid solid: '+name)
    parts.append((name,mat,group,shape))

def block(x,y,z,dx,dy,dz,r=0,edges=None):
    obj=cq.Workplane('XY').box(dx,dy,dz)
    if r:
        obj=obj.edges(edges).fillet(r) if edges else obj.edges().fillet(r)
    return obj.val().translate((x,y,z))

def disc(x,y,z,r,h,axis='Z',inner=0,bevel=0):
    obj=cq.Workplane('YZ' if axis=='X' else 'XY').circle(r)
    if inner:
        obj=obj.circle(inner)
    obj=obj.extrude(h/2,both=True)
    if bevel:
        obj=obj.edges('%Circle').fillet(bevel)
    return obj.val().translate((x,y,z))

def prism(points,z,thick,r=0):
    a=cq.Workplane('XY').polyline(points).close().extrude(thick)
    if r:
        a=a.edges('|Z').fillet(r)
    return a.val().translate((0,0,z))

def loft(rows):
    api=BRepOffsetAPI_ThruSections(True,False,1e-6)
    api.CheckCompatibility(False)
    api.SetMaxDegree(4)
    for row in rows:
        edges=[]
        for p in row:
            pts=[cq.Vector(*(float(i) for i in v)) for v in p]
            edges.append(cq.Edge.makeLine(*pts) if len(pts)==2 else cq.Edge.makeSpline(pts))
        api.AddWire(cq.Wire.assembleEdges(edges).wrapped)
    api.Build()
    return cq.Shape.cast(api.Shape())

def band(y,outer,inner):
    out=[(x,y,z) for x,z in outer]
    ins=[(x,y,z) for x,z in inner]
    return [out,[out[-1],ins[-1]],ins[::-1],[ins[0],out[0]]]

def cap(y,sign):
    w,h,s=section(y)
    a,b=((-1,1) if not sign else (sign*gap(y)/w,sign))
    samples=np.linspace(a,b,33 if not sign else 18)
    skin=[(w*u,top(y,u)) for u in samples]
    lining=[(w*u*.982,top(y,u)-1.22) for u in samples]
    return band(y,skin,lining)

def wall(y,sign):
    w,h,s=section(y)
    z=s-1.95
    profile=[(.942*w,4.62),(.951*w,4.62+.23*(z-4.62)),
             (.970*w,4.62+.68*(z-4.62)),(.990*w,z)]
    return band(y,[(x*sign,z) for x,z in profile],[((x-1.28)*sign,z) for x,z in profile])

def base(y):
    w=section(y)[0] * .935
    coords=[(-w*.924,1.0),(w*.924,1.0),(w,3.35),(w,4.34),(-w,4.34),(-w,3.35)]
    return [[(x,y,z),(a,y,b)] for (x,z),(a,b) in zip(coords,coords[1:]+coords[:1])]

def build_shell():
    rear=[-59,-58,-55,-50,-43,-35,-26,-19,-10,-3,.0]
    nose=[.68,7,14,17,19,22,25,32,37,42,45,48,51,56,58,59]
    ys=STATIONS[:,0]
    add('Palm hood',0,1,loft([cap(y,0) for y in rear]))
    for sign,side in [(-1,'L'),(1,'R')]:
        add('Trigger '+side,3,2 if sign==-1 else 3,loft([cap(y,sign) for y in nose]))
        grip=loft([wall(y,sign) for y in ys])
        if sign==-1:
            for y in [4.85,18.15]:
                slot=block(-28,y,15.68,10,12.75,5.05,1.60,'|X')
                grip=grip.cut(slot.rotate((0,y,15.68),(1,y,15.68),-6))
        add('Grip '+side,1,4 if sign==-1 else 5,grip)
        for i,sub in enumerate([[-58,-55,-50,-43,-35,-26,-19,-10,-3,0],[.7,12,25,36,46,52,56,58,59]]):
            rows=[]
            for y in sub:
                w,h,s=section(y)
                rows.append(band(y,[(sign*(w-.54),s-1.88),(sign*(w-.54),s-1.31)],
                                   [(sign*(w-1.43),s-1.88),(sign*(w-1.43),s-1.31)]))
            add(('Rear light guide ' if i==0 else 'Trigger trim ')+side,4 if i==0 else 10,
                1 if i==0 else (2 if sign==-1 else 3),loft(rows))
    chassis=loft([base(y) for y in ys])
    chassis=chassis.cut(block(0,0,2.5,12,14,7,2,'|Z'))
    for i,(x,y) in enumerate(SCREWS):
        chassis=chassis.cut(disc(x,y,2.6,1.18,6))
        add('PCB boss '+str(i+1),1,6,disc(x,y,5.42,2.5,2.16,inner=1.18))
    add('Base pan',2,6,chassis)
    add('Front bridge',1,6,block(0,58.5,8.14,33,.96,7.6,.35).cut(block(0,58.5,9.72,11.4,3,4.8,1.9,'|Y')))
    add('Tail closure',1,6,block(0,-58.48,4.99,7,1.0,1.24,.22))
    add('Nose infill',10,6,block(0,56.8,15.15,2.15,3.8,6,.6))
    for i,y in enumerate([-46,46]):
        add('Glide '+str(i+1),8,7,block(0,y,.5,38,8,1,3.9,'|Z'))
    add('Lens glide',8,7,disc(0,0,.5,12.5,1,inner=9.8,bevel=.25))
    for i,y in enumerate([4.85,18.15]):
        v=block(-28.24,y,15.68,2.65,12.28,4.62,1.45,'|X')
        v=cq.Workplane(obj=v).edges('<X').fillet(.46).val()
        v=v.rotate((0,y,15.68),(1,y,15.68),-6)
        add('Thumb '+str(i+1),3,8+i,v)
    add('DPI key',1,10,block(0,9,33.56,1.73,9,2.25,.80,'|Z').rotate((0,9,33.56),(1,9,33.56),-13))
    add('DPI light',4,10,block(0,8,34.775,1.0,3.0,.18,.42,'|Z').rotate((0,9,33.56),(1,9,33.56),-13))

def build_internals():
    board=prism(BOARD,6.5,1.2,1.95)
    for i,(x,y) in enumerate(SCREWS):
        board=board.cut(disc(x,y,7,1.21,5))
        add('Washer '+str(i+1),7,11,disc(x,y,7.75,2.5,.1,inner=1.21))
        bolt=disc(x,y,8.37,1.98,1.12,bevel=.22).fuse(disc(x,y,5.46,1,4.72))
        for dx,dy in [(.52,2.46),(2.46,.52)]:
            bolt=bolt.cut(block(x,y,8.88,dx,dy,.68))
        add('M2 reference '+str(i+1),14,12+i,bolt)
    for x in [-15.5,15.5]:
        for j in [-1,1]:
            board=board.cut(block(x,39.8+j*4.8,7.1,1.68,.74,2))
    add('Controller PCB',6,11,board)
    add('USB C housing',5,11,block(0,54.6,9.72,9.74,8.34,3.97,1.64,'|Y').cut(
        block(0,55.3,9.72,8.96,8.35,3.19,1.42,'|Y')))
    add('USB C tongue',2,11,block(0,54.32,9.72,6.84,6.1,.72,.24,'|Y'))
    for i in range(12):
        add('USB contact '+str(i),7,11,block(-2.75+.5*i,55,10.10,.25,3.45,.04))
    for k,x in enumerate([-15.5,15.5]):
        g=16+k
        add('Switch base '+str(k),10,g,block(x,39.8,8.73,6,12.8,2,.26))
        add('Switch cover '+str(k),15,g,block(x,39.8,11.49,5.95,12.6,3.5,.35))
        add('Plunger '+str(k),4,g,block(x,43.28,13.95,3.18,3.4,1.42,.28))
        for j in [-1,1]:
            add('Terminal '+str(k)+str(j),5,g,block(x,39.8+j*4.8,6.8,1.4,.46,1.85))
        striker=block(x,43.28,17.78,2.9,3.25,6.2,.24)
        trigger=next(item[3] for item in parts if item[2]==2+k)
        striker=min(striker.cut(trigger).Solids(),key=lambda s:s.Center().z)
        add('Striker '+str(k),1,2+k,striker)
    for k,y in enumerate([4.85,18.15]):
        add('Thumb switch '+str(k),10,11,block(-19,y,11.06,4.45,6,6.7,.3))
        add('Thumb post '+str(k),5,11,block(-22.5,y,13,2.5,4.4,2.55,.22))
    add('Wheel switch',11,11,block(7.85,32,11.6,4.5,5.9,7.74,.3))
    add('Wheel switch lever',7,11,block(7.85,32,17.1,3.5,3.65,3.24,.32))
    add('DPI switch',5,11,block(0,10.6,9.3,5,4.65,3.16,.4))
    add('DPI actuator',2,10,block(0,10.6,21.31,1.62,2.4,20.7,.24))
    add('Encoder stand',5,18,block(-7.8,32,15.27,2.72,11.48,15.14,.84,'|X').cut(disc(-7.8,32,20.5,1.68,5,'X')))
    add('Encoder ring',7,18,disc(-9.55,32,20.5,3.5,.74,'X',1.68,.13))
    add('Sensor die reference',2,19,block(0,0,4.9,10.8,11.6,3.2,.48))
    add('Lens carrier',14,19,block(0,0,2.77,9.88,10.95,1,.55,'|Z'))
    add('Optical window',9,19,disc(0,0,1.99,3.8,.55,bevel=.18))
    add('Optical iris',4,19,disc(0,0,1.625,1.38,.18))
    add('Processor',10,11,block(0,-16.5,8.33,8,8,1.2,.2))
    add('Flash',2,11,block(12,-15,8.36,4.4,5.2,1.16,.16))
    add('Crystal',5,11,block(-11,-17,8.36,3.8,5.4,1.15,1.25,'|Z'))
    for k in range(4):
        contacts=[]
        for j in range(14):
            x=-3.25+j*.5
            contacts.append(block(x,-12.095,7.86,.26,.77,.31).rotate((0,-16.5,0),(0,-16.5,1),k*90))
        add('QFN pads '+str(k),5,11,cq.Compound.makeCompound(contacts))
    for k in range(2):
        solder=[]
        ceramic=[]
        for y,x,count in [(-7.5,8,6),(-25,9.4,7),(18,11.5,6),(27,15.7,4),(-34,6.8,5),(9,10.35,5)]:
            for j in range(count):
                a=(x-1.42*j)*(-1 if k else 1)
                ceramic.append(block(a,y,8.19,.78,1.46,.75))
                for s in [-1,1]:
                    solder.append(block(a,y+s*.88,8.17,.83,.3,.8))
        add('Passives '+str(k),11+k*2,11,cq.Compound.makeCompound(ceramic))
        add('Solder '+str(k),5,11,cq.Compound.makeCompound(solder))
    for i in range(6):
        add('SWD '+str(i),7,11,disc(-6.35+2.54*i,-37.5,7.73,.94,.06))
    y,z=WHEEL_Y,WHEEL_Z
    add('Axle',5,20,disc(0,y,z,1.42,20.4,'X',bevel=.15))
    add('Hub',14,20,disc(0,y,z,3.15,7.2,'X',1.45,.32))
    add('Wheel core',1,20,disc(0,y,z,8.57,5.28,'X',3.15,.22))
    add('Wheel rim',15,20,disc(0,y,z,9.7,7.65,'X',8.57,.24))
    for side in [-1,1]:
        add('Light pipe '+str(side),4,20,disc(3.27*side,y,z,8.55,.56,'X',7.65,.12))
        add('Bearing rim '+str(side),5,20,disc(3.27*side,y,z,4,.52,'X',3.2,.12))
        spokes=[]
        for j in range(6):
            spokes.append(block(side*2.93,y,z+5.805,.56,1.08,3.58,.15).rotate((0,y,z),(1,y,z),60*j))
        add('Wheel spokes '+str(side),15,20,cq.Compound.makeCompound(spokes))
    add('Tyre',2,20,disc(0,y,z,10.81,7.35,'X',9.7,.39))
    tread=block(0,y,z+11.03,6.98,.89,.44,.17)
    add('Tread',1,20,cq.Compound.makeCompound([tread.rotate((0,y,z),(1,y,z),360*j/48) for j in range(48)]))

def mesh(s,tol,angle):
    from OCP.BRepLib import BRepLib_ToolTriangulatedShape
    BRepMesh_IncrementalMesh(s.wrapped,tol,False,angle,True)
    verts=[]
    tri=[]
    for face in s.Faces():
        loc=TopLoc_Location()
        geom=BRep_Tool.Triangulation_s(face.wrapped,loc)
        if geom is None:
            continue
        BRepLib_ToolTriangulatedShape.ComputeNormals_s(face.wrapped,geom)
        orientation=-1 if face.wrapped.Orientation()==TopAbs_REVERSED else 1
        start=len(verts)-1
        transform=loc.Transformation()
        for i in range(1,geom.NbNodes()+1):
            point=geom.Node(i).Transformed(transform)
            normal=geom.Normal(i).Transformed(transform)
            if orientation<0:
                normal.Reverse()
            verts.append(point.Coord()+normal.Coord())
        for f in geom.Triangles():
            a,b,c=f.Get()
            if orientation<0: b,c=c,b
            tri.append((a+start,b+start,c+start))
    return np.asarray(verts,'<f4'),np.asarray(tri,'<i4')

def export(write_step=True):
    assy=cq.Assembly(name='ELITEDOM FANG V1 A01')
    ntri=0
    with open(OUT/'fang.bin','wb') as stream, open(CAD/'parts.csv','w') as table:
        writer=csv.writer(table,lineterminator='\n')
        writer.writerow(['id','part','motion_group','solids','x_min','y_min','z_min','x_max','y_max','z_max'])
        stream.write(struct.pack('<I',len(parts)))
        for i,(name,mat,g,shape) in enumerate(parts):
            rgb=bytes.fromhex(MATERIALS[mat])
            assy.add(shape,name=name,color=cq.Color(*(a/255 for a in rgb)))
            bb=shape.BoundingBox()
            writer.writerow([i+1,name,g,len(shape.Solids())]+[f'{a:.3f}' for a in [bb.xmin,bb.ymin,bb.zmin,bb.xmax,bb.ymax,bb.zmax]])
            if name.startswith(('Palm','Grip','Trigger L','Trigger R')):
                v,t=mesh(shape,.018,.09)
            else:
                v,t=mesh(shape,.04,.34)
            ntri+=len(t)
            stream.write(struct.pack('<4I',mat,g,len(v),len(t)))
            v.tofile(stream)
            t.tofile(stream)
    print(len(parts),'items,',ntri,'triangles',flush=True)
    if write_step:
        assy.export(str(CAD/'FANG-V1-A01.step'))
        print('STEP exported',flush=True)

if __name__=='__main__':
    build_shell()
    build_internals()
    export('--mesh-only' not in sys.argv)
