"""Blender build. XYZ metres. Front toward negative Y. Run with Blender from LandingArt."""
from pathlib import Path
import time,sys
start=time.perf_counter()
sys.path.insert(0,str(Path.cwd()))
from finish import *
r=random.Random(114)
def between(a,b):return r.uniform(a,b)
def prism(p,m,a,b,axis=None,e=0,roof=None,caps=True):
    N=len(a);faces=[(i,(i+1)%N,N+(i+1)%N,N+i) for i in range(N)]
    if caps:faces+=[tuple(range(N)),tuple(range(N,2*N))]
    add(p,m,list(a)+list(b),faces,axis or (1,0,0),e,roof)
def beam(p,m,a,b,w,h=None,e=.009):
    a,b=Vector(a),Vector(b);d=(b-a).normalized()
    u=Vector((0,0,1)).cross(d)
    if u.length<.01:u=Vector((1,0,0))
    u.normalize();v=d.cross(u)
    ring=[u*i*w/2+v*j*(h or w)/2 for i,j in ((-1,-1),(1,-1),(1,1),(-1,1))]
    prism(p,m,[a+x for x in ring],[b+x for x in ring],d,e)
def cube(p,m,x,y,z,w,d,h,e=0):
    if h>=max(w,d):beam(p,m,(x,y,z-h/2),(x,y,z+h/2),w,d,e)
    elif w>=d:beam(p,m,(x-w/2,y,z),(x+w/2,y,z),d,h,e)
    else:beam(p,m,(x,y-d/2,z),(x,y+d/2,z),w,h,e)
def tube(p,m,pts,rad,n=7):
    pts=list(map(Vector,pts));verts=[];faces=[]
    u=None
    for i,pt in enumerate(pts):
        d=(pts[min(i+1,len(pts)-1)]-pts[max(i-1,0)]).normalized()
        if u is None:u=d.orthogonal()
        u=(u-u.dot(d)*d).normalized();v=d.cross(u)
        for j in range(n):
            t=2*pi*j/n
            verts.append(pt+rad*(u*cos(t)+v*sin(t)))
            if i:
                a=(i-1)*n+j;b=(i-1)*n+(j+1)%n;faces.append((a,b,b+n,a+n))
    faces.extend([tuple(range(n)),tuple(range(len(verts)-n,len(verts)))])
    add(p,m,verts,faces,(1,0,0))
def loop(p,m,x,y,z,w,h,rad,flat=False,angle=0):
    def point(t):
        a=w*cos(t);b=h*sin(t)
        return (x+a,y+b if flat else y+angle*a,z if flat else z+b)
    tube(p,m,[point(i*pi/9) for i in range(19)],rad,6)
def pin(x,y,z):
    tube('Frame_pegs','Patch',[(x,y,z),(x,y-.067,z)],.036,7)
def rock(p,x,y,z,w,d,h):
    shape=[(-.48,-.36),(-.24,-.5),(.32,-.47),(.51,-.19),(.46,.36),(.13,.5),(-.45,.38)]
    def side(s,t):
        return [(x+w*u*s+between(-.019,.019),y+v*d*s,z+t*h+between(-.014,.014)) for u,v in shape]
    prism(p,'Stone',side(1,-.5),side(.91,.5),e=.012)
def frame():
    for x in [-4.38,.62,4.43]:
        for y in ([-2.64,0,2.68] if x<1 else [-1.84,.42,2.68]):
            top=2.96 if x<1 else 2.39
            rock('Feet_pads',x,y,-.18,.72,.67,.7)
            rock('Feet_caps',x,y,.215,.53,.49,.18)
            beam('Frame_bents','Oak',(x,y,.28),(x+between(-.025,.025),y,top),.255,.263,.016)
            cube('Feet_boot','Tar',x,y,.48,.277,.282,.45,.012)
            cube('Feet_shoe','Iron',x,y,.65,.288,.297,.06,.005)
            for s in (-1,1):
                if abs(y+s*.83)<2.87 and not (x>1 and y<0 and s<0):
                    beam('Frame_knees','Oak',(x,y,top-.92),(x,y+s*.84,top-.17),.151,.158)
        cube('Frame_waler','Oak',x,0 if x<1 else .45,top-.093,.237,6.46 if x<1 else 5.48,.236,.014)
    for y in [-2.64,0,2.68]:
        cube('Frame_tie','Oak',-1.88,y,2.929,5.76,.26,.245,.016)
        for x,dx in [(-4.38,1),(.62,-1)]:
            beam('Frame_brace','Oak',(x,y,1.98),(x+dx*.98,y,2.87),.17,.195)
            if y<0:
                for i in [0,.7]:pin(x+dx*i,y-.11,2.12+i*.81)
        beam('Frame_king','Oak',(-1.88,y,2.96),(-1.88,y,5.1),.222)
        for d in [-1,1]:
            beam('Frame_king','Oak',(-1.88,y,3.16),(-1.88+d*1.39,y,3.86),.14)
    for y in [-1.84,2.68]:
        cube('Lean_tie','Oak',2.52,y,2.31,4.26,.235,.205,.014)
        for x,d in [(.62,1),(4.43,-1)]:
            beam('Lean_knee','Oak',(x,y,1.66),(x+.69*d,y,2.31),.148,.168)
    for x in [-4.32,-3.15,-1.88,-.63,.56,1.81,3.1,4.37]:
        cube('Floor_grounds','Tar',x,0 if x<1 else .4,.098,.19,5.68 if x<1 else 4.79,.235,.007)
    for bay,(x,y,w,d,n) in enumerate([(-1.91,.02,5.32,5.65,23),(2.68,.435,3.85,4.82,19)]):
        for j in range(n):
            cube('Floor_oak',r.choice(['Ash','Ash','Ash','Oak']),x+between(-.027,.027),y+d*((j+.5)/n-.5),.245,w,d/n-.008,.094,.006)
        cube('Floor_sill','Oak',x,y-d*.5,.14,w,.155,.216,.01)
def walls():
    for y in [-1.32,1.34]:
        cube('Wall_west','Lime',-4.38,y,1.38,.17,2.56,2.09)
        cube('Wall_west','Oak',-4.38,y,2.41,.24,2.6,.123)
        for i in range(3):cube('Wall_dado','Ash',-4.487,y,.42+i*.19,.071,2.6,.183,.007)
        beam('Wall_braces','Oak',(-4.49,y-1.23,.88),(-4.49,y+1.23,2.38),.12,.144)
    for x in [-3.13,-.63,1.6,3.48]:
        w=2.5 if x<1 else 1.9;h=2.38 if x<1 else 1.92
        cube('Wall_rear','Lime',x,2.68,.34+h/2,w,.18,h)
        cube('Wall_sill','Tar',x,2.68,.41,w,.265,.234,.01)
        beam('Wall_braces','Oak',(x-w*.46,2.79,.51),(x+w*.46,2.79,h+.28),.126,.152)
    for x in [-1.88,2.52]:cube('Wall_rear','Oak',x,2.68,1.56,.196,.247,2.57 if x<0 else 2.13,.012)
    for i in range(17):
        y=-1.82+(i+.5)*.263;h=between(1.06,1.16)
        cube('Wall_windbreak','Ash',4.43,y,.29+h*.5,.093,.253,h,.006)
    for z in [.55,1.32]:cube('Wall_rail','Oak',4.45,.43,z,.205,4.68,.121,.007)
    for face in [-1,1]:
        y=face*2.68
        for i in range(23):
            x=-1.88+.209*(i-11)
            z=5.12-abs(x+1.88)*.825
            low=3.03+between(-.046,.02)
            if abs(i-11)<=2:low+=.51
            cube('Gable_cladding',r.choice(['Ash','Oak','Ash']),x,y,(low+z)*.5,.202,.107,z-low,.004)
        cube('Gable_hood','Tar',-1.88,y+face*.132,3.59,1.38,.39,.09,.007)
        for i in range(5):cube('Gable_louvre','Oak',-1.88,y,3.07+i*.101,1.13,.152,.052,.003)
        for x in [-2.45,-1.31]:cube('Gable_trim','Patch',x,y+face*.083,3.39,.083,.083,.78,.005)
        for sign in [-1,1]:
            beam('Gable_trim','Oak',(-1.88+sign*.6,y+face*.104,3.09),(-1.88+sign*1.48,y+face*.104,3.84),.11,.133)
def cover():
    for sign in (-1,1,0):
        run=3.05 if sign else 4.42;start=-1.88 if sign else .49
        slope=.814 if sign else .236
        height=5.34 if sign else 3.51
        ymin,ymax=(-3.39,3.32) if sign else (-2.5,3.18)
        def pos(d,y,dz=0):
            return (start+(sign or 1)*d,y,height-slope*d+dz-.062*sin(y*pi/2.72)**2)
        for i in range(10 if sign else 8):
            y=ymin+.19+(ymax-ymin-.38)*i/(9 if sign else 7)
            beam('Cover_spars','Oak',pos(.01,y,-.16),pos(run-.1,y,-.16),.127,.191)
        # Butt-joined underboards seat each course. Offsets preserve the baked lap scale.
        total=math.hypot(1,slope)*run;rows=round(total/.30)
        for i in range(rows):
            d0=i*run/rows;d1=(i+1)*run/rows
            for k in range(4):
                a=ymin+(ymax-ymin)*k/4;b=a+(ymax-ymin)*.25
                q=[pos(d0,a,-.04),pos(d1,a,-.04),pos(d1,b,-.04),pos(d0,b,-.04)]
                prism('Cover_deck','Tar',q,[(x,y,z-.081) for x,y,z in q])
            a=ymin;index=0
            while a<ymax-.005:
                b=min(a+between(.38,.81),ymax)
                if ymax-b<.16:b=ymax
                drip=between(.035,.077);rise=between(.053,.085)
                q=[pos(d0,a),pos(d1+drip,a,rise),pos(d1+drip,b,rise+.006),pos(d0,b)]
                scale=-(sign or 1)*.30*rows/run
                prism('Cover_shakes','Shakes',q,[(x,y,z-.052) for x,y,z in q],roof=(scale,-start*scale,.0))
                index+=1;a=b
        for y in [ymin,ymax]:
            beam('Cover_barge','Oak',pos(-.08,y,.034),pos(run+.14,y,.034),.132,.188,.012)
            beam('Cover_lip','Patch',pos(-.12,y,.122),pos(run+.14,y,.122),.155,.045,.004)
        for j in range(4):
            a=ymin+j*(ymax-ymin)/4
            beam('Cover_fascia','Tar',pos(run,a,-.012),pos(run,a+(ymax-ymin)/4,-.012),.112,.168)
    for i in range(9):
        y=-3.54+.79*i
        beam('Cover_ridge','Oak',(-1.88,y,5.41),(-1.88,y+.83,5.41),.295,.191,.02)
    for s in [-1,1]:
        beam('Cover_horns','Oak',(-1.88+s*.46,-3.41,5.00),(-1.88-s*.31,-3.41,5.74),.16,.14)
    cube('Cover_shoulder','Tar',.68,.38,3.48,.28,5.74,.127,.01)

def threshold(x=-1.88,w=1.88):
    cube('Access_sub','Tar',x,-.6,.238,w-.032,4.49,.056)
    beam('Access_sub','Tar',(x,-2.771,.239),(x,-4.602,-.138),w-.038,.053,0)
    for sign in [-1,1]:
        start=x+sign*w/2;end=-1.88+sign*2.49
        y=-2.66
        cube('Access_newel','Oak',start,y,.81,.164,.175,1.2,.01)
        for h in [.48,1.24]:beam('Access_rail','Oak',(start,y,h),(end,y,h),.127,.13)
        for j in range(5):
            cube('Access_face','Ash',start+(end-start)*(j+.5)/5,y,.835,abs(end-start)/5-.014,.087,.707,.006)
        beam('Access_joist','Tar',(start-sign*.129,-2.76,.19),(start-sign*.129,-4.64,-.189),.166,.17)
    for i in range(10):
        cube('Access_plank','Ash',x,-2.876-.183*i,.248-.038*i,w+between(-.03,.03),.189,.088,.006)
def cloth():
    # Woad sail drying from the right-hand beam, pieced and striped.
    for j in range(10):
        for i in range(11):
            def point(u,v):
                a=u/11;b=v/10
                return (1.04+1.43*a+.094*b*b,-1.99+.056*sin(21*a+.9*b)-.15*b*b,
                    2.255-.14*sin(pi*a)-b*(1.24-.22*a+.046*sin(a*13)))
            q=[point(i,j),point(i+1,j),point(i+1,j+1),point(i,j+1)]
            add('Drying_sail','Flax' if j in [7,9] else 'Woad',q,[(0,1,2,3)])
    for x in [1.05,2.47]:
        loop('Drying_loop','Flax',x,-2.021,2.31,.094,.155,.018)
    for i in range(13):
        a=i/12
        x=1.134+1.43*a
        z=1.015+.22*a-.14*sin(pi*a)-.046*sin(a*13)
        tube('Drying_fringe','Flax',[(x,-2.14+.056*sin(21*a+.9),z),(x+.016,-2.16,z-between(.03,.123))],.009,4)
def bucket(x,y,z):
    for i in range(12):
        t=i*pi/6;t1=t+.50
        def sect(h,a):
            return [(x+(a-d)*cos(b),y+(a-d)*sin(b),z+h) for d,b in [(0,t),(0,t1),(.025,t1),(.025,t)]]
        prism('Gear_pail','Ash',sect(0,.19),sect(.42,.235),(0,0,1))
    for h in [.067,.35]:loop('Gear_hoop','Iron',x,y,z+h,.193+.103*h,.193+.103*h,.018,True)
    tube('Gear_bail','Iron',[(x+.23*cos(i*pi/10),y,z+.38+.25*sin(i*pi/10)) for i in range(11)],.012)
    tube('Gear_base','Tar',[(x,y,z+.012),(x,y,z+.04)],.18,12)
def fittings():
    # Working bench with split end, tool rest and the two sections of a skiff oar.
    for x in [1.48,3.97]:
        for y in [-1.22,-.74]:cube('Gear_bench','Oak',x,y,.708,.117,.13,.862,.007)
        cube('Gear_bench','Oak',x,-.98,1.046,.163,.85,.151,.008)
    for y in [-1.25,-.98,-.71]:cube('Gear_bench','Ash',2.65,y,1.176,3.28,.253,.105,.006)
    for x in [-3.61,-.15]:
        cube('Gear_bunk','Ash',x,.81,.81,.64,2.71,.134,.009)
        for y in [-.22,1.84]:cube('Gear_bunk','Tar',x,y,.54,.52,.163,.53,.008)
    cube('Gear_rack','Oak',-1.86,2.47,1.68,3.73,.14,.17,.008)
    for i in range(8):tube('Gear_hooks','Patch',[(-3.5+i*.46,2.44,1.65),(-3.5+i*.46,2.21,1.73)],.028,6)
    for j in range(4):
        loop('Gear_coils','Flax',-2.97+j*.009,2.27-.022*j,1.28,.24+.023*j,.415,.023)
    bucket(-3.17,-1.65,.296);bucket(3.88,-.01,.296)
    for i in range(6):
        loop('Gear_dry','Flax',-3.72+.017*i,-2.826-i*.034,1.33,.344-i*.019,.51-i*.007,.027)
    tube('Gear_dry','Flax',[(-3.41,-2.89,1.46),(-3.28,-2.918,1.13),(-3.36,-2.96,.66),(-3.25,-3.09,.03)],.021)
    tube('Gear_peg','Patch',[(-3.7,-2.56,1.764),(-3.7,-3.13,1.83)],.054)
    cube('Gear_peg','Oak',-3.7,-2.63,1.577,.11,.125,.66,.006)
    for i in range(5):loop('Gear_bind','Ochre',-3.7,-2.959,1.735+i*.03,.109,.157,.017,True)
    # Partial blade split along the grain, laid against the outer post
    x=4.51;y=-2.16
    shape=[(-.07,0),(-.157,.1),(-.143,.61),(-.053,.83),(-.037,1.37),(-.018,1.33),(.018,1.42),(.039,1.31),(.044,.81),(.145,.59),(.156,.124),(.088,0)]
    prism('Gear_oar','Patch',*([(x+dx-h*.185,y+d+h*.08,h-.09) for dx,h in shape] for d in [-.03,.03]),axis=(-.185,.08,1),e=.005)
    for h in [.44,.51]:
        beam('Gear_dip','Ochre',(x-.144-h*.185,y-.031+h*.08,h-.09),(x+.144-h*.185,y-.031+h*.08,h-.09),.018,.038,.002)
    tube('Gear_oar','Patch',[(2.78,-1.12,1.27),(4.18,-.94,1.27)],.043,9)
    cube('Gear_oar','Patch',4.16,-.94,1.28,.082,.227,.083,.01)
    for j in range(5):loop('Gear_twines','Flax',3.38,-.857,1.25+.029*j,.26,.215,.018,True)
    # Full-height run of the halyard. Front sheave clear of the route.
    beam('Hoist_arm','Oak',(-.21,-2.48,3.19),(-.21,-3.67,3.19),.132,.163)
    beam('Hoist_arm','Patch',(-.21,-2.52,2.77),(-.21,-3.52,3.19),.093)
    loop('Hoist_ring','Iron',-.21,-3.53,3.16,.113,.15,.023)
    tube('Hoist_fall','Flax',[(-.21,-3.53,3.05),(-.21,-3.53,2.27)],.021)
    loop('Hoist_ring','Iron',-.21,-3.53,2.23,.084,.121,.019)
    # Carved ribs and faded wool lashed to the gable
    for j in range(3):
        tube('Gable_braid','Flax',[(-1.88,-3.53,5.35+j*.04),(-1.88,-3.53,5.38+j*.04)],.145,9)
    for i in range(8):
        beam('Gable_drops','Ochre',(-1.88,-3.5,5.35),(-1.95+between(-.12,.12),-3.55,4.76+between(-.14,.06)),.025,.045,0)
    cloth()
if '--entry' in sys.argv:
    pass
elif '--pot' in sys.argv:
    exec((root/'A/kettle.py').read_text())
    assemble()
    save_source(root/'A'/'Kettle_A.blend')
    print('KETTLE A',time.perf_counter()-start)
    sys.exit(0)
else:
    frame();walls();cover();threshold();fittings()
    exec((root/'A/weather.py').read_text())
    weather()
    objects=assemble()
    print('AUTHOR A',time.perf_counter()-start,len(objects),sum(len(o.data.polygons) for o in objects))
    save_source(root/'A'/'Crew_A.blend')
