"""Check every painted GLB against the delivered model: same triangles, nodes and skin. py textures/tools/verify.py   (from asset_production/)"""
import json,struct,numpy as np,glob,os,sys
def rd(p):
    b=open(p,'rb').read(); n=struct.unpack('<I',b[12:16])[0]; j=json.loads(b[20:20+n]); bin=b[28+n:]; out=[]
    for m in j['meshes']:
        for q in m['primitives']:
            def acc(i):
                a=j['accessors'][i]; v=j['bufferViews'][a['bufferView']]; T={5126:'<f4',5123:'<u2',5125:'<u4',5121:'u1'}[a['componentType']]; c={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4}[a['type']]; return np.frombuffer(bin,T,a['count']*c,v.get('byteOffset',0)+a.get('byteOffset',0)).reshape(-1,c)
            P=acc(q['attributes']['POSITION']); I=acc(q['indices']).ravel(); t=np.round(P[I].reshape(-1,3,3),5); t=np.array(sorted(tuple(sorted(map(tuple,x))) for x in t.tolist())); out.append((t,sorted(q['attributes'])))
    return out,sorted(n.get('name','') for n in j['nodes']),len(j.get('skins',[])),[i.get('mimeType') for i in j.get('images',[])]
bad=0
for p in sorted(glob.glob('textures/glb/*.glb')):
    a=rd(p); b=rd('models/glb/'+os.path.basename(p)); same=len(a[0])==len(b[0]) and all(x[0].shape==y[0].shape and np.abs(x[0]-y[0]).max()<2e-5 for x,y in zip(sorted(a[0],key=lambda q:len(q[0])),sorted(b[0],key=lambda q:len(q[0])))); ok=same and set(b[1])<=set(a[1]) and a[2]==b[2]; bad+=not ok
    print(os.path.basename(p),'triangles identical',same,'nodes',set(b[1])<=set(a[1]),'skins',a[2],b[2],'tex',len(a[3]),a[0][0][1],os.path.getsize(p)//1024,'KB')
print('BAD',bad)
