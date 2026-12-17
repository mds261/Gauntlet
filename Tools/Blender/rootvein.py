"""Rootvein. Authored in cm, +X forward. Head and chest origins match the four Vinish bind poses."""
import bpy, random
from math import sin, cos, pi, tau
from mathutils import Vector as V
from pathlib import Path
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.context.scene.unit_settings.scale_length=.01
out=Path(__file__).resolve().parents[2]/'ArtSource/Rootvein'
rng=random.Random(531)
rand=rng.uniform
verts=[]; faces=[]; uvs=[]; ids=[]; mats={}
for n,c in dict(Peat='332624',Rind='75452e',Husk='273239',Marrow='c3a678',Brine='216364',Gill='9c3720',Stone='545d50',Moss='5b7135',Heart='921f11',Amber='ff9933',Spore='42dfbd').items():
    m=mats[n]=bpy.data.materials.new(n)
    m.diffuse_color=tuple((int(c[j:j+2],16)/255)**2.2 for j in (0,2,4))+(1,)
def skin(rows,mat,tile=1):
    # Closed rings, longitudinal UVs with a split seam. Winding points outwards.
    n=len(rows[0]); offset=len(verts); h=len(rows)-1
    for row in rows: verts.extend(row)
    for j in range(h):
        for i in range(n):
            a=offset+j*n+i; b=offset+j*n+(i+1)%n
            faces.append((a,b,b+n,a+n))
            uvs.extend(((i/n,j*tile/h),((i+1)/n,j*tile/h),((i+1)/n,(j+1)*tile/h),(i/n,(j+1)*tile/h)))
            ids.append(mat)
    for end in [0,1]:
        ix=list(range(n)) if end else list(reversed(range(n)))
        faces.append(tuple(offset+end*h*n+i for i in ix))
        uvs.extend((.5+.46*cos(tau*i/n),.5+.46*sin(tau*i/n)) for i in ix)
        ids.append(mat)
def arc(p,rad,mat,flat=1,n=10,steps=13,flute=.07,ridge=.055,axis=(0,1,0),tile=1):
    a,b,c,d=map(V,p)
    rows=[]; ref=V(axis)
    for j in range(steps+1):
        t=j/steps; s=1-t
        ctr=a*s**3+b*3*t*s*s+c*3*t*t*s+d*t**3
        tangent=((b-a)*s*s+(c-b)*2*s*t+(d-c)*t*t).normalized()
        if j==0 and abs(tangent.dot(ref))>.94:ref=V((1,0,0)) if abs(tangent.x)<.9 else V((0,0,1))
        u=(ref-tangent*ref.dot(tangent)).normalized(); ref=u
        v=tangent.cross(u)
        size=max(.055,rad(t) if callable(rad) else rad*(1-t)**.78)
        row=[]
        for i in range(n):
            q=tau*i/n
            r=size*(1+flute*cos(5*q+t*3)+ridge*sin(39*t+.6*cos(q))*(1-t))
            row.append(ctr+r*(u*cos(q)+v*(flat*sin(q))))
        rows.append(row)
    skin(rows,mat,tile)
def bulb(org,scale,mat,n=10,h=7,k=.055,lean=0):
    rows=[]
    for j in range(h+1):
        p=(j/h-.5)*(pi-.10); row=[]
        for i in range(n):
            q=tau*i/n
            r=cos(p)*(1+k*(sin(q*3+2*p)+.5*sin(5*q-p)))*(1-.11*sin(p))
            row.append(V(org)+V((scale[0]*r*cos(q)+lean*sin(p),scale[1]*r*sin(q),scale[2]*sin(p))))
        rows.append(row)
    skin(rows,mat)
def finish(name,where):
    m=bpy.data.meshes.new(name)
    m.from_pydata(verts,[],faces); m.update()
    assert not m.validate(),name
    keys=list(dict.fromkeys(ids))
    for key in keys:m.materials.append(mats[key])
    uv=m.uv_layers.new()
    for l,p in zip(uv.data,uvs):l.uv=p
    for f,key in zip(m.polygons,ids):f.material_index=keys.index(key);f.use_smooth=len(f.vertices)==4
    ob=bpy.data.objects.new(name,m);bpy.context.collection.objects.link(ob)
    bpy.ops.object.select_all(action='DESELECT'); ob.select_set(True); bpy.context.view_layer.objects.active=ob
    bpy.ops.export_scene.fbx(filepath=str(out/(name+'.fbx')),use_selection=True,apply_unit_scale=True,axis_forward='-Y',axis_up='Z',use_triangles=True,bake_anim=False,mesh_smooth_type='FACE',add_leaf_bones=False)
    print('RV_GEO',name,sum(len(f)-2 for f in faces),keys)
    ob.location=where
    for a in [verts,faces,uvs,ids]:a.clear()

# Blind Stalker: fused nasal shield, recurved listening vanes and a fan of exposed dorsal ribs.
bulb((3,0,10),(13,9.1,8),'Marrow',18,12,.045,-1)
for s in (-1,1):
    arc([(14,3*s,5),(11,8*s,10),(0,10*s,14),(-15,13*s,20)],4,'Husk',.65,12,19)
    arc([(3,6*s,12),(-7,9*s,15),(-19,12*s,21),(-29,8*s,17)],3.4,'Marrow',.67,12,21)
    arc([(1,7*s,5),(-4,17*s,6),(-13,22*s,18),(-20,21*s,12)],1.5,'Gill',.86)
    for i in range(4):
        bulb((11-i*3,6.9*s,10+i*1.2),(1.45,1.55,1.85),'Husk',8,5)
        arc([(6-i*3,s*7,5),(5-i*3,s*10,3),(4-i*3,s*12,-2),(7-i*3,s*13,-5-i)],1.2,'Marrow',.66,7,8)
finish('RVBlindSkull',(0,0,155))
for s in (-1,1):
    for j in range(5):
        x=14-j*5
        arc([(x,s*6,15-j),(x-5,s*15,32-j*2),(x-12,s*23,35-j*3),(x-22,s*(30-j),28-j*4)],4.3-j*.34,'Marrow',.61,10,16)
        arc([(x,s*7,17-j),(x-4,s*14,30-j*2),(x-11,s*21,32-j*3),(x-17,s*25,29-j*4)],2.7,'Gill',.5,8,10)
    for j in range(3):
        arc([(2,s*10,12-j*6),(9,s*25,10-j*5),(19,s*14,-2-j*4),(17,s*3,-1-j*5)],3.8,'Husk',.6,9,13)
finish('RVBlindMantle',(-2,0,130))
# Spitter: fluted gill fans with slender pale rays and luminous pressure sacs.
for s in (-1,1):
    for j in range(6):
        x=4-j*2; h=30-j*6; y=20+10*sin(pi*j/6)
        p=[(x,s*8,7-j),(x-6,s*16,h*.32),(x-14,s*y*.95,h*.85),(x-24,s*y,h)]
        arc(p,lambda t:4.8*(1-t**2)**.65,'Brine',.62,12,15,.12,.025,axis=(0,.3*s,1))
        arc([(a,b,c+1.7) for a,b,c in p],1.27,'Marrow',1,8,12)
        bulb((x-10,s*(y*.71),h*.55+1),(1.7,1.8,1.45),'Spore',7,5)
    bulb((2,s*11,-3),(7,4.5,5.5),'Brine')
    for j in range(3):bulb((5-j*3,s*15,-2-j),(1.2,1,1.1),'Spore',7,5)
finish('RVTideFrill',(183,0,169))
for s in (-1,1):
    for j in range(3):
        bulb((-14-j*5,s*(17-j*3),15-j*10),(11,9,13),'Brine',14,9,.06,4)
        bulb((-16-j*5,s*(22-j*3),17-j*10),(8,6,9),'Spore',12,8,.1,3)
        arc([(-4-j*5,s*14,21-j*10),(-16-j*5,s*28,30-j*10),(-29-j*5,s*27,20-j*10),(-35-j*5,s*17,5-j*10)],4,'Husk')
for j in range(5):
    arc([(-8-4*j,0,28-j*6),(-22-4*j,0,45-j*7),(-32-4*j,0,48-j*9),(-38-j*4,0,43-j*10)],5,'Brine',1.5,10,12)
finish('RVTideGlands',(160,0,135))

# Cyclops: a burden of splintered roots and shale, leaving the eye and jaw free.
for s in (-1,1):
    arc([(3,s*12,11),(-2,s*36,13),(-14,s*38,53),(-27,s*27,57 if s>0 else 39)],8,'Rind',.93,15,27,.12,.065)
    for i in range(3):
        arc([(-3,s*23,16+i*5),(-12,s*33,24+i*5),(-16,s*(42+i*3),23+i*8),(-22,s*(46+i*2),32+i*8)],3.8-i*.45,'Marrow',.88,11,15)
    for j in range(3):bulb((3-j*5,s*16,14+j*2),(7,6,6),'Stone',10,7,.14)
finish('RVCairnBrow',(330,0,209))
for s in (-1,1):
    for j in range(4):
        bulb((-10-j*2,s*(31-j*4),30-j*10),(18,17-j,14),'Stone',13,8,.19,-6)
        arc([(-14,s*25,27-j*7),(-5,s*63,46-j*6),(-28,s*54,48-j*7),(-39,s*49,54-j*7)],7.5,'Rind',.7,12,16)
        bulb((-7,s*(33-j*4),39-j*10),(11,12,7),'Moss',10,6,.19)
    for j in range(3):
        arc([(-7,29*s,42-j*3),(18,s*49,48-j*5),(40,s*23,-2-j*4),(29,-s*8,-9-j*4)],3.2,'Rind',.55,10,16)
    for j in range(3):
        bulb((8+j*4,s*(31-j*3),36-j*6),(14,16,10),'Stone',12,7,.16,-4)
        arc([(10,s*23,30-j*5),(21,s*48,39-j*5),(20,s*47,45-j*5),(9,s*53,51-j*6)],4,'Rind')
    arc([(33,s*7,2),(39,s*8,-3),(38,s*12,-13),(35,s*6,-22)],2.8,'Rind')
bulb((32,0,-9),(5,10,12),'Stone',13,9,.12)
bulb((36,0,-9),(2.6,5,8),'Marrow',10,6)
finish('RVCairnYoke',(317,0,159))
# Broodmother is ~34x source scale in game. Pieces here are already sized to the 165 cm in-game body.
for s in (-1,1):
    arc([(6,s*12,5),(37,s*54,-5),(60,s*26,-48),(51,s*3,-39)],12,'Husk',.78,16,24,.05,.1)
    for j in range(4):
        y=7+j*6; z=13-j*j*.9
        bulb((28-j*3,s*y,z),(7,6,6),'Husk')
        bulb((32-j*3,s*y,z+1),(5,5,5),'Amber')
    for j in range(3):
        arc([(0,s*17,5),(20,s*47,1),(30+j*9,s*48,-23),(37+j*7,s*37,-27)],3.8,'Marrow')
finish('RVMatronFace',(570,0,80))
for s in (-1,1):
    for j in range(6):
        x=-8-j*20
        arc([(x,0,38),(x+7,30*s,104-j*3),(x-6,96*s,56),(x-16,71*s,-10)],14-j*.45,'Husk',.60,14,22)
        arc([(x,0,47),(x+7,30*s,109-j*3),(x-6,97*s,59),(x-16,73*s,1)],4,'Marrow',.7,10,18)
        for k in range(2):
            bulb((x-6,s*(22+22*k),77-j*2-8*k),(9,11,12),'Amber',10,7,.12)
    for j in range(4):
        arc([(-32-j*22,s*3,47),(-44-j*22,s*16,84),(-59-j*22,s*27,97),(-85-j*22,s*23,104-j*5)],10,'Gill',.65)
finish('RVMatronBrood',(480,0,78))
# Joint-to-joint segments along +X. The runtime scales each to its actual bind length.
for upper in (True,False):
    for j in range(3):
        x=18+27*j
        r=(13.6+j*.9) if upper else (14-j*2.35)
        arc([(x-15,0,0),(x-3,0,1),(x+8,0,2),(x+19,0,2)],lambda t:r*(.74+.36*sin(2.44*t)),'Husk',1.02,14,10,.065,.035)
        arc([(x-14,0,r*.54),(x-6,0,r*1.26),(x+11,0,r*1.04),(x+22,0,r*1.33)],4.3,'Marrow',.64,9,10)
        for s in (-1,1):
            arc([(x-9,s*(r-3),0),(x,s*r*1.1,1),(x+14,s*r*1.3,2),(x+20,s*r*1.38,5)],3.1,'Gill',.74,7,7)
    if upper:
        bulb((98,0,1),(16,16,17),'Husk',14,9)
        arc([(94,0,9),(97,0,19),(109,0,23),(114,0,33)],8,'Gill',1,11,14)
        for s in (-1,1):bulb((99,s*14,4),(7,4,5),'Marrow')
    finish('RVFemur' if upper else 'RVTibia',(600,160 if upper else 200,0))

# Nursery: seven articulated rib hinges, one pulsing cluster, a woven bed with satellite eggs.
arc([(0,0,-6),(-52,0,42),(-20,0,106),(34,0,99)],lambda t:17*(1-t)**.63,'Husk',.61,17,32,.11,.085,tile=1.65)
for s in [-1,1]:
    arc([(1,s*9,0),(-43,s*15,38),(-18,s*10,98),(33,s*.7,99)],4.4,'Marrow',1,11,22)
    for j in range(4):
        x=-23+abs(j-1)*3
        arc([(x,s*6,22+j*13),(x-12,s*14,26+j*13),(x-16,s*18,34+j*13),(x-15,s*20,41+j*13)],4,'Rind',1,9,10)
        bulb((x-6,s*8,27+j*13),(3,3,4),'Amber',8,5)
finish('RVValve',(70,340,0))
bulb((0,0,38),(36,35,45),'Heart',21,16,.1)
for i in range(17):
    a=i*2.39996; r=16 if i<5 else 37
    x=r*cos(a);y=r*sin(a);z=63-i*2.65
    bulb((x,y,z),(13,14,21),'Amber' if i%3 else 'Heart',14,10,.09,2)
    for k in range(3):
        d=k*tau/3
        arc([(x,y,z-21),(x+20*cos(d),y+19*sin(d),z-8),(x+16*cos(d),y+16*sin(d),z+17),(x,y,z+21)],2,'Gill',1,7,12)
finish('RVClutch',(0,340,14))
def radial(a,r,z):return V((r*cos(a),r*sin(a),z))
for i in range(19):
    a=i*2.39996; l=rand(87,166)
    arc([radial(a,12,9),radial(a+.75,90,rand(30,65)),radial(a-.33,l*.65,-9),radial(a+.12,l,1)],rand(7,15),'Rind',.76,10,16,.15,tile=2)
    arc([radial(a,46,3),radial(a+.4,109,50),radial(a+.1,104,0),radial(a-.25,133,1)],4,'Husk',1,8,10)
    for j in range(3):
        z=rand(4,12)
        bulb(radial(a+j*.085,rand(76,102),z*.7),(z*.7,z*.7,z),'Amber' if j==2 else 'Heart',8,5)
finish('RVBower',(0,340,0))

# Broken abbey foundations. Branching, fluted tap roots, bracket fungi, moss cushions and luminous fruit.
def shelf(x,y,z,w):
    # Asymmetric kidney-shaped conks, layered ochre rims
    for j,(off,sz,ma) in enumerate([(0,1,'Marrow'),(.065,.96,'Gill'),(.145,.73,'Rind')]):
        rows=[]
        for k in range(6):
            a=(k/5-.5)*3.05
            row=[]
            for q in (tau*i/15 for i in range(15)):
                r=cos(a)*(.80+.20*cos(q)+.075*sin(5*q+.8))
                row.append(V((x,y,z))+w*V((.84*r*cos(q)*sz,r*sin(q)*sz,off+sin(a)*.105+.11*r*cos(q)+.054*sin(3*q)*r)))
            rows.append(row)
        skin(rows,ma)
# Grounded runner with braided rootlets, broken stones and a colony of young fungi.
for j in range(5):
    s=(-1)**j
    arc([(-64,s*6,-3),(-5,s*rand(22,46),rand(15,27)),(12,s*rand(-15,9),2),(rand(48,102),s*rand(10,42),-2)],rand(5,11),'Peat',.68,10,16,tile=2)
for j in range(23):
    x=rand(-72,24);y=rand(-28,28);r=rand(3,15)*(1-(x+72)/170)
    bulb((x,y,.8),(r*1.4,r,r*.7),'Stone' if j%3 else 'Moss',8,4,.19)
for j in range(6):shelf(rand(-49,-34),rand(-16,9),rand(4,10),rand(4,10))
finish('RVDrift',(300,500,0))
for variant in range(2):
    for j in range(9):
        x=rand(-8,23);y=rand(-85,85);z=rand(11,37)
        bulb((x,y,z*.27),(rand(19,38),rand(22,48),z),'Stone',10,6,.19)
        if j%2:bulb((x+6,y,z*.88),(24,28,z*.42),'Moss',9,5,.23)
    for j in range(5):
        s=(-1)**j
        a=rand(-68,68);h=rand(115,234) if j else 262
        arc([(-15,a,h),(55,a+s*70,h*.58),(5,a-s*53,13),(rand(59,90),a+s*76,-4)],lambda t: 2+(.51+.56*sin(t*3.3))*(22-j*2.5),'Peat',.84,12,19,.17,tile=2)
        arc([(0,a+4,h*.84),(37,a+62*s,h*.42),(14,a-50*s,40),(95,a-40*s,-4)],7,'Rind',.74,9,15,.09,tile=2)
        for i in range(3):
            arc([(3,a,73),(32,a+i*s*14,36),(25+i*17,a-s*35,8),(58+i*27,a-65*s,-5)],4.7,'Peat',.81,7,10)
    for j in range(5):
        shelf(22,(-1)**variant*18+16*sin(j*2),29+j*13,rand(14,29))
    for j in range(12):
        x,y=rand(29,57),rand(-63,63);h=rand(19,48);k=rand(3,8)
        arc([(x,y,1),(x+7,y-2,17),(x+10,y+4,h-5),(x+13,y,h)],lambda t:1.6-.65*t,'Marrow',1,6,5)
        bulb((x+13,y,h),(k,k,k*.57),'Spore',8,4,.12)
    finish('RVBank'+str(variant),(300,variant*280+280,0))
bpy.ops.wm.save_as_mainfile(filepath=str(out/'Rootvein.blend'),compress=True)
