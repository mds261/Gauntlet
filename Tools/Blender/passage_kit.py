"""Original modular architectural reliefs, aisle ribs and loot. Centimetres, +X out.
Run in a clean Blender session with -- ArtSource/Passages. Uses existing Realm/Abbey slots.
"""
import random
import sys
from math import sin, cos, pi, tau
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import kit_lib as kit
from kit_lib import pv, box, tube, profile, rect, loft, new, done, sheet, ball, poly

out = kit.init()
random.seed(1471)
stone, wood, iron, gold = 'PStone', 'PWood', 'PIron', 'PGold'


def arch(a, y, base, radius, width, depth, count, material):
    # Separate wedge stones. Recessed joints retain their profile at game zoom.
    for k in range(count):
        t0, t1 = (k+.026)*pi/count, (k+.974)*pi/count
        outer = radius+width+(9 if k == count//2 else 0)
        edge = [(y+r*cos(t), base+r*sin(t)) for r,t in
                ((radius,t0),(outer,t0),(outer,t1),(radius,t1))]
        loft(a, [[pv(x,l,z) for l,z in edge] for x in (-5, depth+(6 if k==count//2 else 0))],material)


def arcade():
    a = new('CloisterBays')
    for y in (-80,80):
        box(a,0,y,7,11,112,124,iron)
        for r in range(-2,3):
            box(a,8,y+r*19,10,7,6,125+38*cos(r*.58),wood)
        arch(a,y,127,55,19,23,9,stone)
        for z in (24,97): box(a,11,y,z,9,115,8,iron)
        for s in (-1,1):
            for j in range(3): box(a,8,y+s*64,42*j,27,19,41,stone)
    for y in (-154,0,154):
        for z,w,h in ((0,31,19),(20,23,168),(189,28,11),(201,32,13)):
            box(a,9,y,z,31,w,h,stone,top=.94)
    box(a,7,0,216,32,330,12,stone)
    done(a)


def stockade():
    a = new('ThornPalisade')
    for n in range(13):
        y=(n-6)*25
        h=random.uniform(183,233)
        tube(a,4,y,0,h,14,12,wood,7,0,2)
        tube(a,4,y,h,h+32,12,.6,wood,7,0,2)
    for z in (38,143):
        box(a,21,0,z,14,322,19,wood,top=.97)
        for n in (-3,-2,-1,0,1,2,3):
            ball(a,pv(29,n*48,z+10),4,iron,4)
    for s in (-1,1):
        loft(a,[rect(30,s*139,16,10,24),rect(30,s*15,166,10,24)],wood)
        for z in (11,133,183): box(a,28,134*s,z,24,23,12,iron)
    done(a)


def furnace():
    a = new('KilnVents')
    for y in (-99,0,99):
        box(a,0,y,13,15,87,148,iron)
        for offset in range(-3,4):
            box(a,9,y+offset*11,24,6,6,106 if abs(offset)<3 else 90,'PCoal')
        for z in (42,75,110): box(a,12,y,z,9,85,9,iron)
        arch(a,y,126,41,16,24,7,iron)
        box(a,10,y,4,35,94,16,stone)
    for y in (-149,-50,50,149):
        box(a,11,y,0,26,17,206,iron)
        for z in (19,91,191): ball(a,pv(25,y,z),6,iron,5)
    for z in (150,203): box(a,14,0,z,16,328,14,iron)
    done(a)


def rib():
    # Broken springing of a vault. Opposite halves leave the character visible.
    a = new('VaultSpring')
    for z,dx,w,h in ((0,65,100,21),(22,57,78,12),(35,44,60,135),
                     (171,55,72,16),(188,64,91,12)):
        box(a,0,0,z,dx,w,h,stone,top=.96)
    for s in (-1,1):
        profile(a,18,s*27,[(29,12),(39,9),(167,9),(171,12)],stone,8)
    for k in range(5):
        ends=[]
        for j in (.02,.98):
            t=(k+j)*.235
            ends.append([pv(121-r*cos(t),y,200+r*sin(t))
                         for y,r in ((-31,95),(31,95),(31,130),(-31,130))])
        loft(a,ends,stone)
    # Band and flame in a forged basket.
    box(a,27,0,101,34,10,12,iron)
    profile(a,46,0,[(99,6),(111,17),(126,21)],iron,8)
    profile(a,46,0,[(125,17),(139,13),(150,7),(162,.5)],'PLava',7)
    for k in range(6):
        x,y=cos(k*pi/3),sin(k*pi/3)
        loft(a,[poly(2,110,4,ox=46+15*x,oy=15*y),poly(2,139,4,ox=46+22*x,oy=22*y)],iron)
    done(a)


def casks():
    a = new('Cooperage')
    for x,y,h in ((-41,-34,107),(30,-12,86),(-24,45,98)):
        scale=h/100
        def radius(t): return scale*(31+6*sin(pi*t))
        for i in range(16):
            ts=[(i+j)*tau/16 for j in (.025,.975)]
            loft(a,[[pv(x+(radius(t)-dr)*cos(angle),y+(radius(t)-dr)*sin(angle),t*h)
                     for dr,angle in ((0,ts[0]),(0,ts[1]),(4,ts[1]),(4,ts[0]))]
                    for t in (0,.24,.5,.76,1)],wood)
        for t in (.06,.27,.69,.91):
            tube(a,x,y,t*h,(t+.048)*h,radius(t)+1,radius(t+.048)+1,iron,16,0,2)
        for i in range(-3,4):
            box(a,x+i*7.6*scale,y,h-6,7.3*scale,2*(27**2-(i*7.6)**2)**.5*scale,3,wood)
        tube(a,x+10,y,h-3,h,4,4,iron,7,0,2)
    done(a)


def treasure():
    a=new('PilgrimHoard')
    # Low stacks, intact and overturned cups, scattered coins and rubies.
    for ix in range(-4,5):
        for iy in range(-3,4):
            dist=(ix*ix+iy*iy)**.5
            if dist>4.3: continue
            x,y=ix*17+random.uniform(-3,3),iy*17+random.uniform(-3,3)
            h=max(2,(4.5-dist)*random.uniform(4,10))
            tube(a,x,y,0,h,8,8,gold,8,0,2)
            if h>10: tube(a,x,y,h-6,h-4,8.5,8.5,iron,8,0,2)
            if random.random()<.16: profile(a,x,y,[(h,3),(h+8,11),(h+14,6)],'PGlassR',6)
    for x,y,z in ((-22,12,22),(40,30,4)):
        profile(a,x,y,[(z,14),(z+3,13),(z+8,4),(z+23,4),(z+30,15),(z+47,18),(z+47,15),(z+32,9)],gold,10)
    box(a,-33,-33,7,66,38,20,wood,.2)
    for y in (-45,-31,-17): box(a,-33,y,27,62,12,12,gold,.2,top=.84)
    done(a)


for make in (arcade, stockade, furnace, rib, casks, treasure):
    make()
# Rotate the presentation copies after export to show the relief faces.
for obj in kit.OBJS:
    obj.rotation_euler.z = -pi/2
sheet(kit.OBJS,out,'Passages.blend',per_row=3,spacing=(416,340),scale=1530,aim=(416,170,119),size=(1200,740),eye=(-230,-1420,990))
