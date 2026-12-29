import sys; import os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from comune import *
sc=reset()
giallo=mat('giallo','ffcf00',.2,coat=.5,bump=.03,scala=9)
nero=mat('nero','050506',.04,coat=.3)
opaco=mat('opaco','0b0b0d',.5)
cromo=mat('cromo','d9dce2',.12,metal=1)
R=5.0
bpy.ops.mesh.primitive_uv_sphere_add(segments=256,ring_count=128,radius=R)
s=bpy.context.object; s.data.materials.append(giallo); liscia(s)
def contorno(a,b,e,n=256,cz=0):
    p=[]
    for i in range(n):
        t=2*math.pi*i/n; c,si=math.cos(t),math.sin(t)
        p.append((a*math.copysign(abs(c)**(2/e),c), cz+b*math.copysign(abs(si)**(2/e),si)))
    return p
def suSfera(x,z,r): return -math.sqrt(max(r*r-x*x-z*z,.01))
# visiera: calotta nera lucida che segue la sfera
VA,VB,VCZ=4.74,3.86,-.05
def calotta(nome,a,b,e,r,m,cz):
    bm=bmesh.new(); N,K=192,40; anelli=[]
    bordo=contorno(a,b,e,N,0)
    c=bm.verts.new((0,suSfera(0,cz,r),cz))
    for k in range(1,K+1):
        f=k/K
        anelli.append([bm.verts.new((x*f,suSfera(x*f,cz+z*f,r),cz+z*f)) for x,z in bordo])
    for i in range(N): bm.faces.new((c,anelli[0][i],anelli[0][(i+1)%N]))
    for k in range(K-1):
        for i in range(N): bm.faces.new((anelli[k][i],anelli[k+1][i],anelli[k+1][(i+1)%N],anelli[k][(i+1)%N]))
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces)
    me=bpy.data.meshes.new(nome); bm.to_mesh(me); bm.free(); o=obj(nome,me,m); liscia(o); return o
calotta('visiera',VA,VB,2.9,R*1.012,nero,VCZ)
def tubo(nome,punti,r,m):
    cu=bpy.data.curves.new(nome,'CURVE'); cu.dimensions='3D'; cu.bevel_depth=r; cu.bevel_resolution=8
    sp=cu.splines.new('POLY'); sp.points.add(len(punti)-1)
    for p,v in zip(sp.points,punti): p.co=(*v,1)
    sp.use_cyclic_u=True
    o=bpy.data.objects.new(nome,cu); bpy.context.collection.objects.link(o); cu.materials.append(m); return o
tubo('cornice',[(x,suSfera(x,z+VCZ,R*1.014),z+VCZ) for x,z in contorno(VA,VB,2.9)],.12,cromo)
tubo('gola',[(x,suSfera(x,z,R*1.018),z) for x,z in contorno(4.12,3.36,7)],.07,opaco)
# antenna
def asta(a,b,r,m):
    a,b=Vector(a),Vector(b); d=b-a
    bpy.ops.mesh.primitive_cylinder_add(radius=r,depth=d.length,location=(a+b)/2,vertices=32)
    o=bpy.context.object; o.rotation_euler=d.to_track_quat('Z','Y').to_euler(); o.data.materials.append(m); liscia(o)
def palla(c,r,m):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=64,ring_count=32,radius=r,location=c); o=bpy.context.object; o.data.materials.append(m); liscia(o)
asta((2.1,-1.2,4.2),(3.25,-1.2,5.25),.11,cromo); asta((3.2,-1.2,5.2),(4.3,-1.2,6.2),.07,cromo)
palla((4.38,-1.2,6.28),.27,giallo)
cilindro('collare',(2.3,-1.2,4.37),.34,.5,cromo,.1)
# piede con plancia e pomelli
prisma('piede',rett(0,-5.25,8.0,1.5,.3),-5.2,-1.0,giallo,.22,6)
prisma('plancia',rett(0,-5.25,7.3,.96,.14),-5.27,-5.0,nero,.04,3)
for x in (-2.75,2.75):
    cilindro('ghiera',(x,-5.34,-5.25),.34,.18,cromo,.06)
    cilindro('pomo',(x,-5.55,-5.25),.25,.3,mat('g'+str(x),'202024',.35,bump=.4,scala=25),.07)
    prisma('tacca',rett(x,-5.11,.05,.2,.02,3),-5.73,-5.69,cromo)
prisma('gomma',rett(0,-6.08,6.4,.24,.1),-4.6,-1.6,opaco,.06,3)
mondo(sc,(.85,.84,.82,1),(.3,.24,.12,1),.6)
luce('chiave',(-14,-22,17),(13,13),4400)
luce('striscia',(19,-12,4),(2,18),1500)
luce('riempi',(6,-24,-8),(14,5),600,(1,.9,.75))
luce('contro',(8,10,14),(10,3),2500)
S=float(sys.argv[-1]) if sys.argv[-1].isdigit() else 64
camera(sc,-5.4,5.4,-6.45,6.6,1080,int(S),'tv.png')
