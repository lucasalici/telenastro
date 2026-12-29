import bpy, bmesh, math, sys
from mathutils import Vector
def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc=bpy.context.scene
    sc.render.engine='CYCLES'; sc.cycles.device='CPU'; sc.cycles.use_denoising=True
    sc.render.film_transparent=True
    sc.view_settings.view_transform='Standard'
    sc.render.image_settings.file_format='PNG'; sc.render.image_settings.color_mode='RGBA'
    return sc
def lin(h):
    f=lambda c: c/12.92 if c<=.04045 else ((c+.055)/1.055)**2.4
    return tuple(f(int(h[i:i+2],16)/255) for i in (0,2,4))+(1,)
def mat(nome,hexc,rough=.3,metal=0,coat=0,bump=0,scala=60):
    m=bpy.data.materials.new(nome); m.use_nodes=True
    n=m.node_tree.nodes; b=n['Principled BSDF']
    b.inputs['Base Color'].default_value=lin(hexc); b.inputs['Roughness'].default_value=rough
    b.inputs['Metallic'].default_value=metal; b.inputs['Coat Weight'].default_value=coat; b.inputs['Coat Roughness'].default_value=.05
    if bump:
        t=n.new('ShaderNodeTexNoise'); t.inputs['Scale'].default_value=scala; t.inputs['Detail'].default_value=3
        c=n.new('ShaderNodeTexCoord'); m.node_tree.links.new(c.outputs['Object'],t.inputs['Vector'])
        k=n.new('ShaderNodeBump'); k.inputs['Strength'].default_value=bump; k.inputs['Distance'].default_value=.05
        m.node_tree.links.new(t.outputs['Fac'],k.inputs['Height']); m.node_tree.links.new(k.outputs['Normal'],b.inputs['Normal'])
    return m
def obj(nome,me,m):
    o=bpy.data.objects.new(nome,me); bpy.context.collection.objects.link(o)
    me.materials.append(m); return o
def liscia(o):
    for p in o.data.polygons: p.use_smooth=True
def prisma(nome,punti,y0,y1,m,smusso=0,seg=4):
    """punti (x,z) del contorno, estrusi in profondità da y0 (davanti) a y1"""
    bm=bmesh.new()
    a=[bm.verts.new((x,y0,z)) for x,z in punti]; b=[bm.verts.new((x,y1,z)) for x,z in punti]
    n=len(punti)
    bm.faces.new(a); bm.faces.new(b[::-1])
    for i in range(n): bm.faces.new((a[i],b[i],b[(i+1)%n],a[(i+1)%n]))
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces)
    me=bpy.data.meshes.new(nome); bm.to_mesh(me); bm.free()
    o=obj(nome,me,m)
    if smusso:
        v=o.modifiers.new('s','BEVEL'); v.width=smusso; v.segments=seg; v.limit_method='ANGLE'; v.angle_limit=math.radians(50)
        liscia(o)
    return o
def rett(cx,cz,w,h,r,seg=10):
    p=[]
    for sx,sz,a0 in ((1,1,0),(-1,1,90),(-1,-1,180),(1,-1,270)):
        for i in range(seg+1):
            a=math.radians(a0+90*i/seg)
            p.append((cx+sx*(w/2-r)+r*math.cos(a), cz+sz*(h/2-r)+r*math.sin(a)))
    return p
def cilindro(nome,c,r,d,m,smusso=.05,asse='y',seg=64):
    pts=[(c[0]+r*math.cos(2*math.pi*i/seg), c[2]+r*math.sin(2*math.pi*i/seg)) for i in range(seg)]
    return prisma(nome,pts,c[1]-d/2,c[1]+d/2,m,smusso)
def luce(nome,pos,dim,forza,colore=(1,1,1)):
    l=bpy.data.lights.new(nome,'AREA'); l.shape='RECTANGLE'; l.size,l.size_y=dim; l.energy=forza; l.color=colore
    o=bpy.data.objects.new(nome,l); bpy.context.collection.objects.link(o); o.location=pos
    o.rotation_euler=(-Vector(pos)).to_track_quat('-Z','Y').to_euler()
    o.visible_camera=False
    return o
def mondo(sc,sopra,sotto,forza=1):
    w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True
    n=w.node_tree.nodes; l=w.node_tree.links
    c=n.new('ShaderNodeTexCoord'); s=n.new('ShaderNodeSeparateXYZ'); r=n.new('ShaderNodeValToRGB'); m=n.new('ShaderNodeMapRange')
    l.new(c.outputs['Generated'],s.inputs[0]); m.inputs['From Min'].default_value=-1
    l.new(s.outputs['Z'],m.inputs['Value']); l.new(m.outputs['Result'],r.inputs['Fac'])
    r.color_ramp.elements[0].color=sotto; r.color_ramp.elements[1].color=sopra
    l.new(r.outputs['Color'],n['Background'].inputs['Color']); n['Background'].inputs['Strength'].default_value=forza
def camera(sc,x0,x1,z0,z1,px,campioni,out):
    cam=bpy.data.cameras.new('c'); cam.type='ORTHO'
    w,h=x1-x0,z1-z0; cam.ortho_scale=max(w,h)
    o=bpy.data.objects.new('c',cam); bpy.context.collection.objects.link(o); sc.camera=o
    o.location=((x0+x1)/2,-60,(z0+z1)/2); o.rotation_euler=(math.pi/2,0,0)
    sc.render.resolution_x=px; sc.render.resolution_y=round(px*h/w)
    sc.cycles.samples=campioni; sc.render.filepath=out
    bpy.ops.render.render(write_still=True)
