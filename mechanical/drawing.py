"""Generate 1:1 A3 arrangement DXF and read its curves back for the film."""
from pathlib import Path
import math
import ezdxf
from ezdxf.enums import TextEntityAlignment as Align
from ezdxf import units
from ezdxf import zoom
import numpy as np
from form import SCREWS, BOARD, section, top, gap, WHEEL_Y, WHEEL_Z, WHEEL_R

folder=Path(__file__).parent
work=folder.parent/'build'
work.mkdir(exist_ok=True)
file=folder/'FANG-V1-A01.dxf'
d=ezdxf.new('R2013',setup=True,units=units.MM)
d.header['$MEASUREMENT']=1
m=d.modelspace()
layers={'FRAME':(8,18),'OUTLINE':(7,35),'JOINT':(4,20),'CENTERLINE':(1,13),
        'HIDDEN_REF':(8,13),'ELECTRONICS':(3,18),'DIMENSIONS':(2,18),'TEXT':(7,18)}
for name,(color,lw) in layers.items():
    d.layers.add(name,color=color,lineweight=lw,linetype='DASHED' if name=='HIDDEN_REF' else 'CENTER' if name=='CENTERLINE' else 'CONTINUOUS')
d.dimstyles.duplicate_entry('EZDXF','FANG-MM')
style=d.dimstyles.get('FANG-MM')
style.dxf.update(dict(dimlfac=1.0,dimtxt=2.7,dimasz=2.05,dimdec=2,dimzin=8,dimexo=.85,dimexe=1.25,dimtad=1,dimgap=.68,dimclrd=2,dimclrt=2,dimclre=2,dimscale=1,dimpost='<>'))
def attr(layer):
    return {'layer':layer}
def label(x,y,txt,height=2.75,align=Align.MIDDLE_LEFT,layer='TEXT'):
    m.add_text(txt,height=height,dxfattribs=attr(layer)).set_placement((x,y),align=align)
def path(points,layer='OUTLINE',close=False):
    m.add_lwpolyline(list(points),close=close,dxfattribs=attr(layer))
def line(x1,y1,x2,y2,layer='FRAME'):
    m.add_line((x1,y1),(x2,y2),dxfattribs=attr(layer))
def circ(x,y,r,layer='JOINT'):
    m.add_circle((x,y),r,dxfattribs=attr(layer))
def rect(x,y,w,h,layer='FRAME'):
    path([(x,y),(x+w,y),(x+w,y+h),(x,y+h)],layer,True)
def box(x,y,w,h,r,layer='JOINT',a=0):
    coords=[]
    for i in range(4):
        cx=(1 if i in [0,3] else -1)*(w/2-r)
        cy=(1 if i<2 else -1)*(h/2-r)
        for j in range(10):
            theta=(i*90+j*10)*math.pi/180
            p,q=cx+r*math.cos(theta),cy+r*math.sin(theta)
            coords.append((x+p*math.cos(a)-q*math.sin(a),y+p*math.sin(a)+q*math.cos(a)))
    path(coords,layer,True)
def dim(a,b,base,angle=0):
    m.add_linear_dim(base=base,p1=a,p2=b,angle=angle,dimstyle='FANG-MM',
                     dxfattribs=attr('DIMENSIONS')).render()
def axes(x,y,dx,dy):
    line(x-dx,y,x+dx,y,'CENTERLINE')
    line(x,y-dy,x,y+dy,'CENTERLINE')
def plan(x,y):
    samples=np.linspace(-59,59,245)
    span=section(samples)[:,0]
    path([(x+q,y+p) for p,q in zip(samples,span)]+[(x-q,y+p) for p,q in zip(samples[::-1],span[::-1])],close=True)
    line(x-28.75,y,x+28.75,y,'JOINT')
    for s in [-1,1]:
        path([(x+s*28.65,y+.68)]+[(x+s*gap(p),y+p) for p in np.linspace(.68,59,120)],'JOINT')
        path([(x+s*(q-.55),y+p) for p,q in zip(samples,span) if -58<p<0],'HIDDEN_REF')
    for v in [4.85,18.15]:
        box(x-28.24,y+v,2.65,12.28,.38)
    box(x,y+9,1.73,8.8,.7)
    box(x,y+WHEEL_Y,7.35,WHEEL_R*2,.85)
    for a in np.arange(-75,76,7.5):
        yy=y+WHEEL_Y+WHEEL_R*math.sin(math.radians(a))
        line(x-3.45,yy,x+3.45,yy,'JOINT')
    box(x,y+54.6,9.74,8.34,.5,'HIDDEN_REF')
    axes(x,y,35,65)
    circ(x,y,5.6,'HIDDEN_REF')
    for a,b in SCREWS:circ(x+a,y+b,1.18,'HIDDEN_REF')
    dim((x-31,y-26),(x+31,y-26),(x,y-71))
    dim((x-5,y-59),(x-19,y+59),(x-43,y),90)
def profile(x,y):
    pts=np.linspace(-59,59,213)
    spans=section(pts)
    heights=spans[:,1]
    path([(x+1,y-59),(x+1,y+59)]+[(x+h,y+p) for h,p in zip(heights[::-1],pts[::-1])],close=True)
    for z in [3.35,4.34,4.62]:
        line(x+z,y-59,x+z,y+59,'JOINT')
    for a in [0,1.3,1.95]:
        path([(x+s-a,y+p) for p,s in zip(pts,spans[:,2])],'JOINT')
    line(x+23,y,x+35.65,y,'JOINT')
    for b in [4.85,18.15]:
        box(x+15.68,y+b,4.62,12.28,1.45,'JOINT',math.radians(6))
    for yy in [-46,46,0]:
        box(x+.5,y+yy,1,8 if yy else 25,.1,'OUTLINE')
    for r in [WHEEL_R,9.7,3.15,1.42]:
        circ(x+WHEEL_Z,y+WHEEL_Y,r,'HIDDEN_REF')
    # Exposed wheel arc above the nominal crown.
    arc=[]
    for a in np.linspace(-1.45,1.45,128):
        b=WHEEL_Y+WHEEL_R*math.sin(a)
        z=WHEEL_Z+WHEEL_R*math.cos(a)
        if z>=section(b)[1]:arc.append((x+z,y+b))
    path(arc)
    axes(x+WHEEL_Z,y+WHEEL_Y,14,14)
    rect(x+6.5,y-40,1.2,98,'HIDDEN_REF')
    line(x,y-66,x,y+62,'CENTERLINE')
    dim((x,y-46),(x+38,y-19),(x,y-71))
    dim((x+19.25,y+59),(x+20.5,y+32),(x+48,y+46),90)
    dim((x+20.5,y+32),(x,y),(x+48,y+15),90)
def pcb(x,y):
    # Rounded board corners, viewed from above.
    centered=[]
    for i,p in enumerate(BOARD):
        a,b,c=[np.array(BOARD[n%len(BOARD)],float) for n in [i-1,i,i+1]]
        u=(a-b)/np.linalg.norm(a-b)
        v=(c-b)/np.linalg.norm(c-b)
        angle=math.acos(np.clip(u@v,-1,1))
        o=b+1.95*(u+v)/np.linalg.norm(u+v)/math.sin(angle/2)
        p1=b+u*1.95/math.tan(angle/2)
        p2=b+v*1.95/math.tan(angle/2)
        for k in np.linspace(0,1,10):
            vec=p1*(1-k)+p2*k-o
            centered.append(o+vec/np.linalg.norm(vec)*1.95+[x,y])
    path(centered,'OUTLINE',True)
    for a,b in SCREWS:
        circ(x+a,y+b,2.5,'ELECTRONICS')
        circ(x+a,y+b,1.21,'OUTLINE')
        axes(x+a,y+b,3.55,3.55)
    for a in [-15.5,15.5]:
        box(x+a,y+39.8,6,12.8,.26,'ELECTRONICS')
        for b in [-4.8,4.8]:rect(x+a-.84,y+39.8+b-.37,1.68,.74,'OUTLINE')
    box(x,y+54.6,9.74,8.34,.1,'ELECTRONICS')
    box(x,y-16.5,8,8,.2,'ELECTRONICS')
    box(x-11,y-17,3.8,5.4,1.25,'ELECTRONICS')
    box(x+12,y-15,4.4,5.2,.16,'ELECTRONICS')
    box(x,y,10.8,11.6,.48,'HIDDEN_REF')
    box(x,y+WHEEL_Y,7.65,22.5,.45,'HIDDEN_REF')
    for i in range(6):circ(x-6.35+2.54*i,y-37.5,.94,'ELECTRONICS')
    axes(x,y,31,64)
    dim((x-16,y-34),(x+16,y-34),(x,y-53))
    dim((x-21,y+28),(x+21,y+28),(x,y+67))
    dim((x+21,y+28),(x+16,y-34),(x+35,y),90)
    dim((x-24,y+19),(x+24,y+19),(x,y-65))
    label(x,y-73,'4X DIA 2.42   /   THRU',2.25,Align.MIDDLE_CENTER)
def front(x,y):
    w,h,s=section(59)
    path([(x+u*w,y+top(59,u)) for u in np.linspace(-1,1,81)]+[(x+w*.94,y+4.4),(x+w*.86,y+1),(x-w*.86,y+1),(x-w*.94,y+4.4)],close=True)
    box(x,y+9.72,11.4,4.8,1.9,'OUTLINE')
    box(x,y+9.72,9.74,3.97,1.64)
    box(x,y+9.72,8.96,3.19,1.42)
    line(x-18,y+4.34,x+18,y+4.34,'JOINT')
    axes(x,y+9.72,22,12)
    dim((x-5.7,y+9.72),(x+5.7,y+9.72),(x,y-5))
    dim((x+5.7,y+7.32),(x+5.7,y+12.12),(x+25,y+10),90)

def sheet():
    rect(8,8,404,281)
    line(8,263,412,263)
    line(8,98,412,98)
    line(8,38,412,38)
    for x in [113,197,289]:
        line(x,98,x,263)
    label(16,276,'ELITEDOM    /    FANG V1',6)
    label(192,276,'GENERAL ARRANGEMENT',4)
    label(404,276,'MECH    /    A01',3.5,Align.MIDDLE_RIGHT)
    for x,txt in [(16,'01    PLAN'),(121,'02    LEFT PROFILE'),(205,'03    PCB INTERFACE'),(297,'04    DATUM SCHEDULE')]:
        label(x,255,txt,3,Align.MIDDLE_LEFT,'JOINT')
    plan(66,183)
    profile(132,183)
    pcb(242,179)
    for i,(f,val) in enumerate([('REF','X      /      Y      /      Z'),('Optical axis','0      /      0      /      -'),
            ('Wheel axle','0      /     32     /    20.5'),('PCB top','-      /      -      /     7.7'),
            ('Front pair','+/-21    /     28    /    -'),('Rear pair','+/-16    /    -34    /    -'),
            ('USB center','0      /      -      /    9.72'),('Hood split','-      /      0      /      -')]):
        yy=242-11*i
        line(297,yy-5.5,403,yy-5.5)
        label(297,yy,f)
        label(341,yy,val,2.6)
    for i,txt in enumerate(['Origin at sensor axis on desk.','+Y to nose, +Z up, +X right.',
            'Dashed curves show internal references.','Nominal shapes. Verify the optical stack,',
            'switch travel and fits before tooling.']):
        label(297,145-8*i,txt,2.57)
    for i,(name,b) in enumerate([('A    /    Y -26',-26),('B    /    Y 12',12),('C    /    Y 46',46)]):
        x=58+91*i
        w,h,s=section(b)
        label(x,91,name,2.7,Align.MIDDLE_CENTER,'JOINT')
        axes(x,68,35,21)
        for a,c in [(-1,1)] if b<0 else [(-1,-gap(b)/w),(gap(b)/w,1)]:
            xx=np.linspace(a,c,68)
            path([(x+w*u,47+top(b,u)) for u in xx]+[(x+.982*w*u,47+top(b,u)-1.22) for u in xx[::-1]],close=True)
        for k in [-1,1]:
            path([(x+k*.942*w,51.62),(x+k*.990*w,47+s-1.95),
                  (x+k*(.990*w-1.28),47+s-1.95),(x+k*(.942*w-1.28),51.62)],'JOINT',True)
        rect(x-w*.925,48,w*1.85,3.34,'JOINT')
        board_w=22.5 if b>35 else 21
        rect(x-board_w,53.5,2*board_w,1.2,'ELECTRONICS')
    line(289,38,289,98)
    label(298,91,'05    NOSE APERTURE    /    Y 59',2.7,Align.MIDDLE_LEFT,'JOINT')
    front(346,59)
    for x in [221,295,352]:line(x,8,x,38)
    label(15,28,'FANG  /  WIRED MOUSE    +    SECTION PROFILES',3.3)
    label(15,17,'CONCEPT REVIEW ONLY     /     NOT FOR FABRICATION',2.7,Align.MIDDLE_LEFT,'JOINT')
    for x,head,val in [(229,'DRAWING','FG-ME-001'),(303,'SCALE     /    MM','1 : 1'),(360,'A3    /    REV A01','01    OF    01')]:
        label(x,29,head,2.4)
        label(x,17,val,3.4)
    zoom.extents(m,factor=1.04)
    d.header['$EXTMIN']=(0,0,0)
    d.header['$EXTMAX']=(420,297,0)
    d.saveas(file)

def readback():
    doc=ezdxf.readfile(file)
    audit=doc.audit()
    dims=doc.modelspace().query('DIMENSION')
    print('DXF', doc.dxfversion,'mm',doc.units==units.MM,'dimensions',[round(e.get_measurement(),3) for e in dims])
    print('audit',len(audit.errors),'errors',len(audit.fixes),'fixes')
    assert not audit.errors and not audit.fixes and doc.units==4 and len(dims)==11
    for dim in dims:
        value=next(e.plain_text() for e in dim.virtual_entities() if e.dxftype()=='MTEXT')
        assert abs(float(value.replace(',','.'))-dim.get_measurement())<.005, value
    with open(work/'drawing.txt','w') as out:
        for ent in doc.modelspace():
            typ=ent.dxftype()
            layer=ent.dxf.layer
            if layer not in ['OUTLINE','JOINT','CENTERLINE','HIDDEN_REF','ELECTRONICS']:continue
            if typ=='LWPOLYLINE':
                pts=list(ent.get_points('xy'))
                if ent.closed:pts.append(pts[0])
            elif typ=='LINE':
                pts=[(a.x,a.y) for a in [ent.dxf.start,ent.dxf.end]]
            elif typ=='CIRCLE':
                pts=[(a.x,a.y) for a in ent.flattening(.025)]
            else:continue
            if min(b for a,b in pts)<106:continue
            x,y=pts[0]
            col=0 if x<113 else 1 if x<197 else 2
            dx,dy=[(66,183),(132,183),(242,179)][col]
            for (a,b),(c,e) in zip(pts,pts[1:]):
                print(col,list(layers).index(layer),round(a-dx,4),round(b-dy,4),round(c-dx,4),round(e-dy,4),file=out)

if __name__=='__main__':
    sheet()
    readback()
