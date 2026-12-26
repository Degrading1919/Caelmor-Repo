# read-only: natural closed edge loops at each modular cut, and the shortest ring if there is none
import bpy, bmesh, json, math, heapq
from mathutils import Vector
D='.work/char/lab/'
S=[('neck','Neck','Head',.0,1),('waist','Spine','Spine1',-.6,1.2),('upper arm (sleeve)','LeftArm','LeftForeArm',.3,.85),('wrist','LeftForeArm','LeftHand',.75,1.15),('thigh/hem','LeftUpLeg','LeftLeg',.25,.85),('shin (boot top)','LeftLeg','LeftFoot',.2,.75),('ankle','LeftLeg','LeftFoot',.8,1.0)]
for n in ('own5k','own10k'):
    bpy.ops.wm.open_mainfile(filepath=D+n+'_rig.blend'); o=next(x for x in bpy.data.objects if x.type=='MESH'); J=json.load(open(D+n+'_rig.json'))['joints']; vg={g.index:g.name for g in o.vertex_groups}
    bm=bmesh.new(); bm.from_mesh(o.data); bm.transform(o.matrix_world); bm.verts.ensure_lookup_table()
    print('==',n,'poles(valence!=4) %d of %d verts'%(sum(len(v.link_edges)!=4 for v in bm.verts),len(bm.verts)))
    seen=set(); loops=[]
    for e in bm.edges:
        if e in seen: continue
        c=[e.verts[0]]; v=e.verts[1]; cur=e; es=[e]; ok=False
        while len(es)<400:
            if v is c[0]: ok=True; break
            c.append(v)
            if len(v.link_edges)!=4 or len(v.link_faces)!=4: break
            nx=[x for x in v.link_edges if not set(x.link_faces)&set(cur.link_faces)]
            if len(nx)!=1: break
            cur=nx[0]; es.append(cur); v=cur.other_vert(v)
        if ok: seen.update(es); loops.append(c)
    def info(c,A,ax,L):
        u=ax.orthogonal().normalized(); w=ax.cross(u); P=[v.co-A for v in c]; th=[math.atan2(p.dot(w),p.dot(u)) for p in P]
        wind=sum((th[(i+1)%len(th)]-th[i]+math.pi)%(2*math.pi)-math.pi for i in range(len(th)))/(2*math.pi); t=[p.dot(ax) for p in P]
        return wind,sum(t)/len(t)/L,max(t)-min(t),max((p-ax*p.dot(ax)).length for p in P)
    for name,a,b,lo,hi in S:
        A,Bv=Vector(J[a]),Vector(J[b]); ax=(Bv-A); L=ax.length; ax.normalize()
        if name in('waist',): ax=Vector((0,0,1)); L=(Bv-A).z
        R=.3 if name=='waist' else .14
        hit=[]
        for c in loops:
            w,t,sp,r=info(c,A,ax,L)
            if abs(abs(w)-1)<.05 and lo<=t<=hi and r<R: hit.append((round(t,2),len(c),round(sp*1000),len({vg[g.group] for v in c for g in o.data.vertices[v.index].groups if g.weight>.02})))
        hit.sort(key=lambda h:h[2])
        # tidy ring by path search: sweep planes, cheapest closed path crossing a cut half-plane
        best=None
        for k in range(9):
            t0=lo+(hi-lo)*k/8; Q=A+ax*L*t0; u=Vector((0,-1,0)); u=(u-ax*u.dot(ax)).normalized(); w=ax.cross(u)
            near=[v for v in bm.verts if abs((v.co-Q).dot(ax))<.05 and ((v.co-Q)-ax*(v.co-Q).dot(ax)).length<R]; ns=set(near); ang={v:math.atan2((v.co-Q).dot(w),(v.co-Q).dot(u)) for v in near}
            for s in sorted((v for v in near if abs(ang[v])<.5),key=lambda v:abs((v.co-Q).dot(ax)))[:2]:
                dist={(s,0):0}; prev={}; h=[(0,0,s.index,0)]; q=0
                while h:
                    d,_,i,wn=heapq.heappop(h); v=bm.verts[i]
                    if v is s and wn==1: break
                    if d>dist.get((v,wn),9e9): continue
                    for e in v.link_edges:
                        x=e.other_vert(v)
                        if x not in ns: continue
                        dn=ang[x]-ang[v]; wx=wn+(1 if dn<-math.pi else -1 if dn>math.pi else 0)
                        if wx not in(0,1): continue
                        nd=d+e.calc_length()*(1+30*abs((x.co-Q).dot(ax)))
                        if nd<dist.get((x,wx),9e9): dist[(x,wx)]=nd; prev[(x,wx)]=(v,wn); q+=1; heapq.heappush(h,(nd,q,x.index,wx))
                if (s,1) in dist:
                    p=[];k2=(s,1)
                    while k2!=(s,0): p.append(k2[0]); k2=prev[k2]
                    tt=[(v.co-Q).dot(ax) for v in p]; z=(round((max(tt)-min(tt))*1000),len(p),round(t0,2))
                    if best is None or z<best: best=z
        print(f'{name:20} natural closed loops {len(hit)}: {hit[:4]} | best path ring (height spread mm, verts, at) {best}')
