# the Chamesle intro: blender -b -P film.py -- FRAMES|all [WIDTH]
import bpy, math, sys, os
from mathutils import Vector
D=os.path.dirname(os.path.abspath(__file__)); a=sys.argv[sys.argv.index('--')+1:]
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene; W=int(a[1]) if len(a)>1 else 1920
r=sc.render; r.engine='BLENDER_EEVEE'; r.resolution_x=W; r.resolution_y=W*9//16; r.fps=30; sc.frame_end=450
sc.eevee.taa_render_samples=int(a[2]) if len(a)>2 else 24; r.use_motion_blur=True; r.motion_blur_shutter=.45
sc.eevee.use_raytracing=True
sc.view_settings.view_transform='Standard'
FL=132          # the flash
K=1/500; CX=965.5
RED,GREEN,BLUE=(1,.033,.033,1),(0,.52,.125,1),(.045,.1,1,1)

def mat(name,col,emit=0,rough=.3,metal=0,alpha=1,trans=0):
    m=bpy.data.materials.new(name); m.use_nodes=True; b=m.node_tree.nodes['Principled BSDF']; i=b.inputs
    i['Base Color'].default_value=col; i['Roughness'].default_value=rough; i['Metallic'].default_value=metal
    i['Emission Color'].default_value=col; i['Emission Strength'].default_value=emit; i['Alpha'].default_value=alpha
    i['Coat Weight'].default_value=.6; i['Coat Roughness'].default_value=.08
    return m,b
def add(name,data):
    o=bpy.data.objects.new(name,data); sc.collection.objects.link(o); return o
def key(o,path,pts,ease='BEZIER',idx=-1):
    for f,v in pts:
        if isinstance(o,bpy.types.NodeSocket): o.default_value=v; o.keyframe_insert('default_value',frame=f)
        else:
            exec('o.'+path+'=v',{'o':o,'v':v}); o.keyframe_insert(path,frame=f)
def show(o,f0,f1):
    for f,h in ((1,f0>1),(f0,False),(f1,True)):
        o.hide_render=h; o.keyframe_insert('hide_render',frame=f)

# ---- night: three ribbons fly in and lie down as the arches of the C
prof=bpy.data.curves.new('prof','CURVE'); prof.dimensions='2D'
sp=prof.splines.new('POLY'); w,h,c=54*K,26*K,14*K
pts=[]
for sx,sy,a0 in ((1,1,0),(-1,1,90),(-1,-1,180),(1,-1,270)):
    for j in range(5):
        t=math.radians(a0+j*22.5); pts.append((sx*(w-c)+c*math.cos(t),sy*(h-c)+c*math.sin(t)))
sp.points.add(len(pts)-1); sp.use_cyclic_u=True
for p,q in zip(sp.points,pts): p.co=(q[0],q[1],0,1)
po=add('prof',prof); po.hide_render=True
TOP=902
def zz(y): return (TOP-y)*K+.55         # svg down to blender up
tips={}
for n,(R,l0,l1,col,ph) in enumerate(((525,1596,1385,RED,0),(355.25,1534,1420,GREEN,2.1),(185.5,1527,1454,BLUE,4.2))):
    P=[]
    # from far behind the camera, round the place once, and up the first leg
    N=230
    for j in range(N):
        t=j/N; e=t*t*(3-2*t)
        ang=ph*.55+2.4*math.pi*(1-t)**1.15; rad=1.2+9*(1-t)**1.6
        x=math.cos(ang)*rad*1.3; y=-math.sin(ang)*rad*1.1-10*(1-t)**3; z=.2+1.9*math.sin(t*7+ph)*(1-t)+n*.35*(1-t)
        P.append(Vector((x,y,z)))
    leg0=Vector((-R*K,0,zz(l0))); arch=[]
    for j in range(16): arch.append(Vector((-R*K,0,zz(l0)+(zz(TOP)-zz(l0))*j/15)))
    for j in range(1,49):
        t=math.pi-math.pi*j/48; arch.append(Vector((R*K*math.cos(t),0,zz(TOP)+R*K*math.sin(t))))
    for j in range(1,14): arch.append(Vector((R*K,0,zz(TOP)-(zz(TOP)-zz(l1))*j/13)))
    # a smooth bridge from the flight into the leg, from below
    p0=P[-1]; d0=(P[-1]-P[-2]).normalized()*1.6; p3=arch[0]; d3=Vector((0,0,1.5)); br=[]
    for j in range(1,40):
        t=j/40; br.append((1-t)**3*p0+3*(1-t)**2*t*(p0+d0)+3*(1-t)*t*t*(p3-d3)+t**3*p3)
    allp=P+br+arch
    L=[0]
    for u,v in zip(allp,allp[1:]): L.append(L[-1]+(v-u).length)
    fa=L[len(P)+len(br)]/L[-1]
    # points at equal distances: the bevel factor is then a distance
    M=520; Q=[]; k=0
    for j in range(M):
        s=L[-1]*j/(M-1)
        while k<len(L)-2 and L[k+1]<s: k+=1
        q=(s-L[k])/max(1e-9,L[k+1]-L[k]); Q.append(allp[k].lerp(allp[k+1],min(1,q)))
    cu=bpy.data.curves.new('ribbon%d'%n,'CURVE'); cu.dimensions='3D'; cu.twist_mode='Z_UP' if False else 'MINIMUM'
    s=cu.splines.new('POLY'); s.points.add(M-1)
    for p,q in zip(s.points,Q): p.co=(*q,1)
    cu.bevel_mode='OBJECT'; cu.bevel_object=po; cu.use_fill_caps=True
    cu.bevel_factor_mapping_start=cu.bevel_factor_mapping_end='SPLINE'
    o=add('ribbon%d'%n,cu); m,b=mat('glow%d'%n,col,3,.25); cu.materials.append(m)
    d=n*7
    key(cu,'bevel_factor_end',((1,.02),(30+d,.30),(96+d,1.0)))
    key(cu,'bevel_factor_start',((1,0),(40+d,.06),(112+d//2,fa)))
    key(b.inputs['Emission Strength'],'',((1,1.6),(100,1.3),(FL-8,1.6),(FL,26)))
    show(o,1,FL)
    # a light that rides the tip
    li=bpy.data.lights.new('tip%d'%n,'POINT'); li.color=col[:3]; li.energy=120; li.specular_factor=.06; li.shadow_soft_size=.3; lo=add('tip%d'%n,li)
    fc=cu.animation_data.action
    for f in range(1,FL+1,2):
        sc.frame_set(f); u=cu.bevel_factor_end; q=Q[min(M-1,int(u*(M-1)))]; tips[n,f]=q; lo.location=q+Vector((0,-.25,0)); lo.keyframe_insert('location',frame=f)
    show(lo,1,FL)
# the wet floor
bpy.ops.mesh.primitive_plane_add(size=80,location=(0,0,-1.02)); fl=bpy.context.object
m,b=mat('floor',(.004,.006,.014,1),0,.16); fl.data.materials.append(m)
nt=m.node_tree; nz=nt.nodes.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value=5; bu=nt.nodes.new('ShaderNodeBump'); bu.inputs['Strength'].default_value=.12
nt.links.new(nz.outputs[0],bu.inputs['Height']); nt.links.new(bu.outputs[0],b.inputs['Normal']); show(fl,1,FL)
# dust in the night
import random; random.seed(3)
me=bpy.data.meshes.new('dust'); vs=[];fs=[]
for j in range(1000):
    x,y,z=random.uniform(-15,15),random.uniform(-2.5,15),random.uniform(-.9,8); s=random.uniform(.003,.008); i=len(vs)
    vs+=[(x-s,y,z),(x,y,z-s),(x+s,y,z),(x,y,z+s)]; fs.append((i,i+1,i+2,i+3))
me.from_pydata(vs,[],fs); du=add('dust',me); m,b=mat('dust',(.6,.75,1,1),5); me.materials.append(m); show(du,1,FL)
key(du,'location',((1,Vector((0,0,0))),(FL,Vector((.5,-.8,.25)))))

# ---- day
wo=bpy.data.worlds.new('w'); sc.world=wo; wo.use_nodes=True; nt=wo.node_tree; bg=nt.nodes['Background']
def ramp(stops):
    r_=nt.nodes.new('ShaderNodeValToRGB'); e=r_.color_ramp.elements
    for i,(p,c_) in enumerate(stops):
        x=e[i] if i<2 else e.new(p); x.position=p; x.color=(*c_,1)
    return r_
def lin(h): return tuple(((int(h[i:i+2],16)/255)**2.2) for i in (0,2,4))
SKY=[(0,lin('ffd9c0')),(1,lin('123a86')),(.17,lin('e6eef4')),(.36,lin('7fc0ec')),(.66,lin('2f7fd0'))]
# seen by the camera the sky is flat like the poster's; for the glass it goes round
tw=nt.nodes.new('ShaderNodeTexCoord'); sep=nt.nodes.new('ShaderNodeSeparateXYZ'); r1=ramp(SKY); nt.links.new(tw.outputs['Window'],sep.inputs[0])
sp2=nt.nodes.new('ShaderNodeSeparateXYZ'); mr=nt.nodes.new('ShaderNodeMapRange'); mr.inputs['From Min'].default_value=-.5; mr.inputs['From Max'].default_value=.8
r2=ramp(SKY); nt.links.new(tw.outputs['Generated'],sp2.inputs[0]); nt.links.new(sp2.outputs[2],mr.inputs[0]); nt.links.new(mr.outputs[0],r2.inputs[0])
lp=nt.nodes.new('ShaderNodeLightPath'); mx=nt.nodes.new('ShaderNodeMix'); mx.data_type='RGBA'
# a slow drift of light through the sky
wv=nt.nodes.new('ShaderNodeTexNoise'); mp=nt.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(.55,3.2,1); mp.inputs['Rotation'].default_value=(0,0,-.16)
nt.links.new(tw.outputs['Window'],mp.inputs[0]); nt.links.new(mp.outputs[0],wv.inputs[0]); wv.inputs['Scale'].default_value=2.2; wv.inputs['Detail'].default_value=1.2
key(mp.inputs['Location'],'',((FL,(0,0,0)),(450,(-.5,.12,.35))))
ad=nt.nodes.new('ShaderNodeMath'); ad.operation='MULTIPLY_ADD'; ad.inputs[1].default_value=.17; nt.links.new(wv.outputs[0],ad.inputs[0])
sb=nt.nodes.new('ShaderNodeMath'); sb.operation='SUBTRACT'; sb.inputs[1].default_value=.085; nt.links.new(sep.outputs[1],sb.inputs[0]); nt.links.new(sb.outputs[0],ad.inputs[2]); nt.links.new(ad.outputs[0],r1.inputs[0])
nt.links.new(lp.outputs['Is Camera Ray'],mx.inputs[0]); nt.links.new(r2.outputs[0],mx.inputs[6]); nt.links.new(r1.outputs[0],mx.inputs[7])
dk=nt.nodes.new('ShaderNodeMix'); dk.data_type='RGBA'; dk.inputs[6].default_value=(.0016,.0028,.009,1); nt.links.new(mx.outputs[2],dk.inputs[7]); nt.links.new(dk.outputs[2],bg.inputs[0])
key(dk.inputs[0],'',((1,0.),(FL-1,0.),(FL,1.)))

# the C itself, exactly the logo
def stripe(R0,R1,l0a,l0b,l1a,l1b,name):
    cu=bpy.data.curves.new(name,'CURVE'); cu.dimensions='2D'; s=cu.splines.new('POLY'); s.use_cyclic_u=True; q=[]
    q.append((-R1*K,zz(l0a))); 
    for j in range(65): t=math.pi-math.pi*j/64; q.append((R1*K*math.cos(t),zz(TOP)+R1*K*math.sin(t)))
    q+=[(R1*K,zz(l1a)),(R0*K,zz(l1b))]
    for j in range(65): t=math.pi*j/64; q.append((R0*K*math.cos(t),zz(TOP)+R0*K*math.sin(t)))
    q.append((-R0*K,zz(l0b)))
    s.points.add(len(q)-1)
    for p,v in zip(s.points,q): p.co=(v[0],v[1],0,1)
    cu.fill_mode='BOTH'; cu.extrude=.09; cu.bevel_depth=.016; cu.bevel_resolution=4; o=add(name,cu); o.rotation_euler=(math.pi/2,0,0); return o
C=add('C',None)
gl,b=mat('glass',(.85,.9,.97,1),.3,.2); b.inputs['Coat Weight'].default_value=1
key(b.inputs['Emission Strength'],'',((FL,9.),(FL+22,.08),(450,.06)))
for i,q in enumerate(((471,579,1607,1585,1375,1396),(301,409.5,1545,1523,1409,1430),(131.5,239.5,1538,1517,1443,1464))):
    # the outer edge of the left leg is the longer one, as in the logo
    o=stripe(q[0],q[1],q[2],q[3],q[4],q[5],'c%d'%i); o.data.materials.append(gl); o.parent=C; show(o,FL,500)
    z0=o.location.copy()
key(C,'rotation_euler',((FL,(0,0,0)),(FL+34,(0,0,.62)),(FL+96,(0,0,-.16)),(450,(0,0,.10))))
key(C,'location',((FL,Vector((0,0,0))),(FL+44,Vector((0,0,0))),(FL+88,Vector((-2.75,0,-.02))),(450,Vector((-2.75,0,.03)))))
key(C,'scale',((FL,Vector((1,1,1))),(FL+44,Vector((1,1,1))),(FL+88,Vector((.86,)*3))))
su=bpy.data.lights.new('sun','SUN'); su.energy=1.7; su.angle=.2; so=add('sun',su); so.rotation_euler=(.75,.25,.5); show(so,FL,500)
ar=bpy.data.lights.new('area','AREA'); ar.energy=45; ar.size=5; ar.color=(1,.82,.7); ao=add('area',ar); ao.location=(-3,-4,-2.5); ao.rotation_euler=(2.3,0,-.5); show(ao,FL,500)

# wind: thin threads of light that pass
wm=bpy.data.materials.new('wind'); wm.use_nodes=True; n_=wm.node_tree; n_.nodes.clear(); wm.surface_render_method='BLENDED'
em=n_.nodes.new('ShaderNodeEmission'); em.inputs[1].default_value=1.3; tr=n_.nodes.new('ShaderNodeBsdfTransparent'); ms=n_.nodes.new('ShaderNodeMixShader'); ou=n_.nodes.new('ShaderNodeOutputMaterial'); ms.inputs[0].default_value=.33
n_.links.new(tr.outputs[0],ms.inputs[1]); n_.links.new(em.outputs[0],ms.inputs[2]); n_.links.new(ms.outputs[0],ou.inputs[0])
for i in range(16):
    cu=bpy.data.curves.new('wind%d'%i,'CURVE'); cu.dimensions='3D'; s=cu.splines.new('POLY'); s.points.add(159); y0=random.uniform(1.5,7); z0=random.uniform(-2.6,4.2); p_=random.uniform(0,6); am=random.uniform(.12,.45)
    for j,p in enumerate(s.points):
        x=-13+26*j/159; p.co=(x,y0,z0+.09*x+am*math.sin(x*.42+p_)+.1*math.sin(x*1.1+p_*2),1); p.radius=max(.02,math.sin(math.pi*j/159))
    cu.bevel_depth=random.uniform(.004,.013); cu.materials.append(wm); o=add('wind%d'%i,cu); show(o,FL,500)
    f0=FL-20+random.uniform(0,230); du_=random.uniform(70,120)
    key(cu,'bevel_factor_end',((f0,0.),(f0+du_,1.))); key(cu,'bevel_factor_start',((f0+18,0.),(f0+du_+30,1.)))

# words
def words(t,font,size,x,z,f0,step,space=1.0,ext=.012,em=1.0):
    cur=x; f=bpy.data.fonts.load('/usr/local/share/fonts/noto/NotoSans-%s.ttf'%font)
    m,b=mat('txt'+t[:4],(1,1,1,1),em,.35)
    probe=bpy.data.curves.new('p','FONT'); probe.font=f; probe.size=size; pr=add('p',probe); pr.hide_render=True
    def wid(s_):
        probe.body=s_; bpy.context.view_layer.update(); return max(v[0] for v in pr.bound_box)
    for i,ch in enumerate(t):
        if ch!=' ':
            cu=bpy.data.curves.new(t[:3]+str(i),'FONT'); cu.font=f; cu.size=size; cu.body=ch; cu.extrude=ext; cu.bevel_depth=.0025; cu.materials.append(m)
            # where the letter stands in the word, kerning too
            off=wid(t[:i]+ch)-wid(ch) if i else 0
            o=add(cu.name,cu); o.rotation_euler=(math.pi/2,0,0); X=x+off+i*(space-1)*size*.3; f=f
            s=f0+i*step
            key(o,'location',((s,Vector((X+.35,0,z-.55))),(s+22,Vector((X,0,z)))))
            key(o,'rotation_euler',((s,(math.pi/2,-.5,1.1)),(s+24,(math.pi/2,0,0))))
            key(o,'scale',((s,Vector((.01,)*3)),(s+20,Vector((1,)*3)))); show(o,int(s),500)
    bpy.data.objects.remove(pr)
words('Chamesle','Light',1.42,-1.28,.62,FL+72,3.2)
words('Feel the Libre Breeze','Light',.56,-1.2,-.22,FL+112,1.5)
words('chamesle.org','Regular',.24,-1.18,-.78,FL+176,1.2,1.25,.004)

# Taupi looks in from below
im=bpy.data.images.load(D+'/taupi.png'); bpy.ops.mesh.primitive_plane_add(size=1); ta=bpy.context.object; ta.name='Taupi'; ta.rotation_euler=(math.pi/2,0,0)
tm=bpy.data.materials.new('taupi'); tm.use_nodes=True; tm.surface_render_method='BLENDED'; n_=tm.node_tree; n_.nodes.clear()
ti=n_.nodes.new('ShaderNodeTexImage'); ti.image=im; em=n_.nodes.new('ShaderNodeEmission'); tr=n_.nodes.new('ShaderNodeBsdfTransparent'); ms=n_.nodes.new('ShaderNodeMixShader'); ou=n_.nodes.new('ShaderNodeOutputMaterial')
for x,y in ((ti.outputs[0],em.inputs[0]),(ti.outputs[1],ms.inputs[0]),(tr.outputs[0],ms.inputs[1]),(em.outputs[0],ms.inputs[2]),(ms.outputs[0],ou.inputs[0])): n_.links.new(x,y)
ta.data.materials.append(tm); show(ta,FL+190,500); hh=2.0; s0=(hh*im.size[0]/im.size[1],hh,1); T0=FL+196
key(ta,'location',((T0,Vector((3.2,-.6,-3.6))),(T0+13,Vector((3.2,-.6,-1.28))),(T0+20,Vector((3.2,-.6,-1.62))),(T0+27,Vector((3.2,-.6,-1.5))),(450,Vector((3.2,-.6,-1.5)))))
key(ta,'scale',((T0,Vector((s0[0]*.8,s0[1]*1.2,1))),(T0+13,Vector((s0[0]*.93,s0[1]*1.07,1))),(T0+20,Vector((s0[0]*1.08,s0[1]*.93,1))),(T0+27,Vector(s0))))
key(ta,'rotation_euler',((T0+40,(math.pi/2,0,0)),(T0+50,(math.pi/2,.1,0)),(T0+60,(math.pi/2,-.08,0)),(T0+70,(math.pi/2,.06,0)),(T0+82,(math.pi/2,0,0))))

# ---- the camera
cam=bpy.data.cameras.new('cam'); cam.lens=38; co=add('cam',cam); sc.camera=co; aim=add('aim',None)
tc=co.constraints.new('TRACK_TO'); tc.target=aim; tc.track_axis='TRACK_NEGATIVE_Z'; tc.up_axis='UP_Y'
key(co,'location',((1,Vector((3.4,-3.2,-.35))),(58,Vector((-2.6,-6.2,1.5))),(108,Vector((-.9,-6.6,.45))),(FL,Vector((0,-5.9,.42))),(FL+40,Vector((0,-7.4,.4))),(FL+88,Vector((0,-9.6,.35))),(450,Vector((0,-9.2,.3)))))
for f in range(1,83,3):       # first it follows the ribbons, then it settles on the arch
    f-=(f+1)%2; f=max(1,f); t=min(1,f/80); t=t*t*(3-2*t); m=(tips[0,f]+tips[1,f]+tips[2,f])/3
    aim.location=m.lerp(Vector((0,0,.55)),t); aim.keyframe_insert('location',frame=f)
key(aim,'location',((FL,Vector((0,0,.55))),(FL+40,Vector((0,0,.5))),(FL+88,Vector((0,0,.12))),(450,Vector((0,0,.12)))))
key(cam,'lens',((1,24.),(60,32.),(FL,38.)))

# the threads of the ribbons shine a little
r.film_transparent=False
r.image_settings.file_format='PNG' if a[0]!='all' else 'JPEG'
if a[0]=='all': r.image_settings.quality=97; frames=range(1,451)
elif ':' in a[0]: p,q=a[0].split(':'); frames=range(int(p),int(q)); r.image_settings.file_format='JPEG'; r.image_settings.quality=97
else: frames=[int(x) for x in a[0].split(',')]
import time
for f in frames:
    t=time.time(); sc.frame_set(f); r.filepath='%s/f/%s%04d'%(D,'' if a[0]=='all' or ':' in a[0] else 's',f); bpy.ops.render.render(write_still=True); print('FRAME',f,'%.1fs'%(time.time()-t),flush=True)
