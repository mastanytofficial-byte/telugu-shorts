"""Original cotton tee prop. Run blender -b --factory-startup --python factverse/props/tee.py"""
import bpy as b
from math import *
from mathutils import Vector
import os
b.ops.wm.read_factory_settings(use_empty=True)
scene=b.context.scene
scene.render.engine='CYCLES'
scene.cycles.samples=24
scene.cycles.use_denoising=False
scene.render.resolution_x=scene.render.resolution_y=1024
scene.render.resolution_percentage=100
scene.render.film_transparent=True
scene.render.image_settings.file_format='PNG'
scene.render.image_settings.color_mode='RGBA'
scene.world=b.data.worlds.new('studio')
scene.world.color=(.4,.4,.48)
scene.view_settings.view_transform='AgX'
scene.view_settings.look='AgX - Medium High Contrast'
def cotton(col):
    m=b.data.materials.new('knit')
    m.use_nodes=True
    n=m.node_tree.nodes
    bs=n.get('Principled BSDF')
    bs.inputs['Base Color'].default_value=(*col,1)
    bs.inputs['Roughness'].default_value=.81
    bs.inputs['Sheen Weight'].default_value=.20
    tex=n.new('ShaderNodeTexNoise')
    tex.inputs['Scale'].default_value=275
    tex.inputs['Detail'].default_value=2
    bump=n.new('ShaderNodeBump')
    bump.inputs['Strength'].default_value=.46
    bump.inputs['Distance'].default_value=.004
    m.node_tree.links.new(tex.outputs['Fac'],bump.inputs['Height'])
    m.node_tree.links.new(bump.outputs['Normal'],bs.inputs['Normal'])
    return m
mats=list(map(cotton,[(.011,.126,.54),(.98,.82,.54),(.037,.048,.091),(.005,.052,.221),(.99,.23,.018),(.91,.89,.83)]))
def surface(name,n,m,f,which):
    points=[f(i/n,j/m) for i in range(n+1) for j in range(m+1)]
    faces=[]
    for i in range(n):
        for j in range(m):
            a=i*(m+1)+j
            faces.append([a,a+1,a+m+2,a+m+1])
    mesh=b.data.meshes.new(name)
    mesh.from_pydata(points,[],faces)
    ob=b.data.objects.new(name,mesh)
    b.context.collection.objects.link(ob)
    for mat in mats:
        ob.data.materials.append(mat)
    for k,poly in enumerate(mesh.polygons):
        poly.use_smooth=True
        poly.material_index=which((k//m+.5)/n,(k%m+.5)/m,poly.center.x,poly.center.y)
    return ob
def line(path,r,mat):
    cu=b.data.curves.new('seam','CURVE')
    cu.dimensions='3D'
    cu.bevel_depth=r
    cu.bevel_resolution=2
    s=cu.splines.new('POLY')
    s.points.add(len(path)-1)
    for k,v in enumerate(path):s.points[k].co=(*v,1)
    ob=b.data.objects.new('thread',cu)
    b.context.collection.objects.link(ob)
    ob.data.materials.append(mats[mat])
def top(u):
    return 1.22-abs(u)*.34 +.026*sin(u*3)-.379*sqrt(max(0,1-(u/.39)**2))
def width(v):
    return .74-.06*sin(3.45*v)+.033*v+.018*sin(v*15)
def front(a,v):
    u=2*a-1
    x=u*width(v)+.022*sin(9*v)
    y=(1-v)*top(u)+v*(-1.21+.037*sin(6*u+1.2)+.068*u*u)
    z=.165*(1-u**4)+.022*cos(8*u+3*v)
    z+=.046*(.5+.5*cos(u*3+2))*sin(20*u-2.2*sin(4*v+u*2))
    z+=.035*sin(43*u+v*5+sin(v*9))*(u**2+.04)*(.63+.37*sin(v*11+u*2))
    z+=.024*sin(70*u+12*v+cos(4*v))*exp(-8*v)
    z+=.034*sin(y*29+abs(x)*24)*exp(-13*(y-.12)**2)*u**2
    z+=.014*sin(v*23+u*8)
    return x,y,z
def print_tee(u,v,x,y):
    if v>.964:return 3 if v<.968 else 0
    a,c=x*1.04,(y-.238)*1.02
    r=hypot(a,c);t=atan2(c,a)
    
    if r<.323:
        if c<-.15+.59*abs(a) and c<-.08:return 3 if c<-.24+.5*abs(a) else 5
        if c<-.034+abs(a-.078)*-.99+.14:return 2
        if c<-.02+.91*(a+.11) and a<-.07:return 2
        if c<.07-.78*abs(a+.11):return 5
        if c<.026-.76*abs(a+.11):return 2
        if c<.00-.67*abs(a-.128):return 2
        if c<.1 and c%.041<.013:return 0
        return 4 if c<.16 else 1
    if .34<r<.424 and sin(36*t)>.14 and c>-.19:return 1
    return 0
def back(u,v):
    x=(2*u-1)*.44
    return x,1.060-.09*sqrt(1-(2*u-1)**2)-v*.55,-.045+.07*x*x
surface('back',112,32,back,lambda u,v,x,y:5 if abs(x)<.085 and .009<v<.20 else 3)
for side in (-1,1):
    def sleeve(a,v):
        x=side*(.727+.515*a-.23*v)
        y=.889-.36*v-.76*a+.22*a*v
        z=.036-.17*v+.045*sin(10*v-2*a)+.02*sin(v*29+3*a)-.017*sin(11*a)
        return x,y,z
    def sidecolor(a,v,x,y):
        return 1 if .843<a<.891 or .918<a<.944 else 3 if a>.78 else 0
    surface('sleeve',132,124,sleeve,sidecolor)
    for a in [.78,.96]:line([sleeve(a,i/150) for i in range(151)],.003,3)
surface('tee',525,550,front,print_tee)
for a in [.009,.992]:line([front(a,i/175) for i in range(176)],.004,3)
for v in [.964,.975]:line([front(i/220,v) for i in range(221)],.0028,3)
def collar(a,v):
    u=.40*sin(pi*(a-.5))
    x,y,z=front((1+u)/2,0)
    return x*(1+.195*v),y-.075*v*(cos(pi*(a-.5))+.05),z+.019+.014*sin(v*pi)
surface('rib',240,24,collar,lambda a,v,x,y:1 if .29<v<.49 else 3)
for v in [.05,.93]:line([collar(i/180,v) for i in range(181)],.0055,3)
for x,y,z,size,power,col in [(-2,3,3,3.4,265,(1,.92,.83)),(4,1,3,4,130,(.64,.81,1)),(0,3,-2,2,200,(.87,.89,1))]:
    b.ops.object.light_add(type='AREA',location=(x,y,z))
    light=b.context.object
    light.data.energy=power
    light.data.color=col
    light.data.shape='DISK'
    light.data.size=size
    light.rotation_euler=(Vector((0,0,0))-light.location).to_track_quat('-Z','Y').to_euler()
b.ops.object.camera_add(location=(0,-.02,5))
scene.camera=b.context.object
scene.camera.data.type='ORTHO'
scene.camera.data.ortho_scale=2.63
scene.render.filepath=os.path.abspath('factverse/tee.png')
b.ops.render.render(write_still=True)
