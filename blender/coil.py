"""Ringlet coiled cable, built in code. Uses the helpers in pad.py. 1 unit = 1 cm.
blender -b -P coil.py -- strip|wreath|two|macro|hero <w> <h> <samples> <out> | anim <w> <h> <samples> <folder> <step>"""
import sys, os
_a=sys.argv[sys.argv.index('--')+1:]; sys.argv=sys.argv[:sys.argv.index('--')+1]+['lib']; _h=os.path.dirname(os.path.abspath(__file__))
exec(compile(open(os.path.join(_h,'pad.py')).read(),os.path.join(_h,'pad.py'),'exec')); A=_a
import numpy as np
PINK,BUTTER,SKY,MINT,LILAC,TOMATO,CREAM,COBALT,GRAPE='#f7b3c8','#f6d468','#a9cdf0','#a8dcc0','#cbb8f2','#f0512d','#fbf1dc','#2342e0','#5b2fc4'
WR=.30
def spline(pts,n=60):
    p=np.array(pts,float); p=np.vstack([2*p[0]-p[1],p,2*p[-1]-p[-2]]); o=[]
    for i in range(1,len(p)-2):
        t=np.linspace(0,1,n,endpoint=False)[:,None]; a,b,c,d=p[i-1:i+3]; o.append(.5*(2*b+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3))
    return np.vstack(o+[p[-2:-1]])
def helix(path,step=.07):
    """path: x, y, lift, coil radius, pitch. Returns points along the wire."""
    P=path[:,:3]; s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]; n=int(s[-1]/.012); q=np.linspace(0,s[-1],n)
    f=lambda k: np.interp(q,s,path[:,k]); X=np.c_[f(0),f(1)]; R=np.maximum(f(3),0); pi=f(4); T=np.gradient(X,axis=0); T/=np.linalg.norm(T,axis=1)[:,None]+1e-9; N=np.c_[-T[:,1],T[:,0]]
    th=np.cumsum(2*np.pi/pi)*(q[1]-q[0]); z=f(2)+WR+R
    W=np.c_[X[:,0]+N[:,0]*R*np.cos(th),X[:,1]+N[:,1]*R*np.cos(th),z+R*np.sin(th)]
    l=np.r_[0,np.cumsum(np.linalg.norm(np.diff(W,axis=0),axis=1))]; m=max(8,int(l[-1]/step)); u=np.linspace(0,l[-1],m); return np.c_[[np.interp(u,l,W[:,k]) for k in range(3)]].T,l[-1]
def braid(name,col,length,sheen=.5):
    """woven sleeve: two sets of threads crossing"""
    m=mat(name,col,.62,bev=0,spec=.3); n=m.node_tree.nodes; l=m.node_tree.links; p=n['Principled BSDF']; p.inputs['Sheen Weight'].default_value=sheen; p.inputs['Sheen Roughness'].default_value=.4
    uv=n.new('ShaderNodeUVMap'); sx=n.new('ShaderNodeSeparateXYZ'); l.new(uv.outputs[0],sx.inputs[0])
    def M(op,a,b=None):
        q=n.new('ShaderNodeMath'); q.operation=op
        for i,v in enumerate((a,b)):
            if v is None: continue
            if isinstance(v,(int,float)): q.inputs[i].default_value=v
            else: l.new(v,q.inputs[i])
        return q.outputs[0]
    a=M('MULTIPLY',sx.outputs[0],length/(2*math.pi*WR)*2*math.pi*5); b=M('MULTIPLY',sx.outputs[1],2*math.pi*5)
    s1=M('ABSOLUTE',M('SINE',M('ADD',a,b))); s2=M('ABSOLUTE',M('SINE',M('SUBTRACT',a,b))); h=M('MAXIMUM',s1,s2)
    bp=n.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=.55; bp.inputs['Distance'].default_value=.05; l.new(h,bp.inputs['Height'])
    for k in list(p.inputs['Normal'].links): l.remove(k)
    l.new(bp.outputs[0],p.inputs['Normal'])
    mx=n.new('ShaderNodeMix'); mx.data_type='RGBA'; c=hexc(col); mx.inputs[6].default_value=[x*.55 for x in c[:3]]+[1]; mx.inputs[7].default_value=c; l.new(h,mx.inputs[0]); l.new(mx.outputs[2],p.inputs['Base Color']); m['mix']=mx.name; return m
def wire(path,col,name='wire'):
    pts,L=helix(np.array(path,float)); cu=bpy.data.curves.new(name,'CURVE'); cu.dimensions='3D'; cu.bevel_depth=WR; cu.bevel_resolution=5; sp=cu.splines.new('POLY'); sp.points.add(len(pts)-1); sp.points.foreach_set('co',np.c_[pts,np.ones(len(pts))].ravel()); sp.use_smooth=True
    o=bpy.data.objects.new(name,cu); S.collection.objects.link(o); cu.materials.append(braid(name,col,L)); return o,pts
STEEL=None
def steel():
    global STEEL
    STEEL=STEEL or mat('steel','#d8dade',.24,1); return STEEL
def turned(name,prof,n=72,knurl=()):
    """a part turned on a lathe, along +x"""
    rg=[]
    for i,(x,r) in enumerate(prof):
        rg.append([(x,(r-(.035 if i in knurl and j%4<2 else 0))*math.cos(-2*math.pi*j/n),(r-(.035 if i in knurl and j%4<2 else 0))*math.sin(-2*math.pi*j/n)) for j in range(n)])
    o=loft(name,rg,sharp=30); o.data.materials.append(steel()); return o
def joint(x,y,ang=0,z=.62):
    o=turned('joint',[(-1.75,.30),(-1.7,.42),(-.95,.46),(-.9,.60),(-.86,.62),(-.12,.62),(-.08,.58),(.0,.50),(.06,.58),(.1,.62),(.5,.62),(.54,.58),(.9,.50),(.95,.44),(1.7,.42),(1.75,.30)],knurl=(5,4)); o.location=(x,y,z); o.rotation_euler.z=ang; return o
def usb(x,y,ang=0,col='#1f1f21',z=.5):
    r=bpy.data.objects.new('usb',None); S.collection.objects.link(r)
    b=block('ub',2.3,1.2,.78,.38,.16,z=-.39); b.data.materials.append(mat('ub',col,.45)); t=block('ut',.75,.86,.30,.15,.03,z=-.15); t.location.x=-1.5; t.data.materials.append(steel()); c=turned('uc',[(0,.34),(.05,.38),(.6,.36),(.65,.30)],knurl=()); c.location.x=1.12
    for o in (b,t,c): o.parent=r
    r.location=(x,y,z); r.rotation_euler.z=ang; return r
def straight(x0,x1,y,R,p,lift=0,n=30): return [(x0+(x1-x0)*i/n,y,lift,R,p) for i in range(n+1)]
def coilshot(name,w,h):
    if name=='strip':          # six slides, 11 cm each. The camera only tilts, so the joins fall exactly on the slide edges
        for i,c in enumerate((PINK,BUTTER,SKY,MINT,LILAC,TOMATO)):
            me=bpy.data.meshes.new('p'); a,b=i*11-33-(40 if i==0 else 0),i*11-22+(40 if i==5 else 0); me.from_pydata([(a,-40,0),(b,-40,0),(b,40,0),(a,40,0)],[],[(0,1,2,3)]); o=bpy.data.objects.new('p',me); S.collection.objects.link(o); m=mat('p%d'%i,c,.7,bev=0,spec=.2); me.materials.append(m)
        A1=spline([(-29.6,-3.2,.2,0,.8),(-28.4,-3.2,.1,.02,.8),(-27.4,-3.1,0,1.15,.72),(-25,-2.4,0,1.35,.70),(-22,-2.6,0,1.35,.74),(-20,-4.0,0,1.25,1.15),(-17.5,-4.6,0,1.15,1.9),(-14.5,-3.0,0,1.15,1.9),(-12,-2.0,0,1.25,1.2),(-10.4,-2.2,0,1.3,.68),(-6,-3.2,0,1.3,.66),(-2,-3.4,0,1.3,.66),(-.6,-3.3,0,1.25,.7),(.4,-3.2,0,.25,.9),(1.4,-3.3,0,0,1),(4.2,-4.6,0,0,1),(8.6,-4.2,0,0,1),(9.4,-.6,0,0,1),(6.2,.6,.25,0,1),(4.0,-1.4,.55,0,1),(5.4,-4.6,.62,0,1),(8.6,-5.2,.1,0,1),(11.2,-3.6,0,0,1),(13.0,-3.0,0,0,1),(14.6,-3.0,.3,0,1)])
        wire(A1,COBALT,'w1'); usb(-30.8,-3.2,0,'#1b2f9e'); joint(16.2,-3.0)
        A2=spline([(17.8,-3.0,.3,0,1),(18.8,-3.0,.1,.05,.8),(19.8,-3.0,0,1.15,.7),(22,-3.1,0,1.3,.66),(24.5,-3.6,0,1.3,.66),(26.6,-3.3,0,1.3,.68),(27.6,-3.0,0,.9,.75),(28.3,-2.9,.1,0,.9),(29.0,-2.9,.2,0,.9)]); wire(A2,CREAM,'w2'); usb(30.1,-2.9,math.pi,'#e9dcc0')
        world(.5); area((-20,14,30),(0,0,0),16,16000,'#fff6ec'); area((30,-6,24),(0,0,0),20,5200,'#eef2ff')
        a=math.radians(34); d=60; c=bpy.data.cameras.new('c'); c.type='ORTHO'; c.ortho_scale=66; c.sensor_fit='HORIZONTAL'; o=bpy.data.objects.new('c',c); S.collection.objects.link(o); o.location=(0,-d*math.sin(a),d*math.cos(a)); o.rotation_euler=(a,0,0); S.camera=o; c.clip_end=300; return
    if name in ('wreath','wreath2'):
        n=120; r=6.2; bg,col=(PINK,COBALT) if name=='wreath' else (BUTTER,TOMATO); a0,a1=math.radians(-62),math.radians(262)
        P_=[]
        for i in range(n+1):
            t=i/n; a=a0+(a1-a0)*t; k=min(1,t/.035,(1-t)/.035); P_.append((r*math.cos(a),r*math.sin(a),0,1.45*k,.70))
        s0=P_[0]; s1=P_[-1]; out=lambda s,a,sg:[(s[0]+sg*q*math.sin(a)*1.0+0,s[1]-sg*q*math.cos(a),.1,0,.9) for q in (3.2,1.6)]
        wire(spline(out(s0,a0,1)+P_+out(s1,a1,-1)[::-1],8),col); e=out(s0,a0,1)[0]; usb(e[0]+.9*math.sin(a0),e[1]-.9*math.cos(a0),a0+math.pi/2,'#1b2f9e' if name=='wreath' else '#a52f14'); e=out(s1,a1,-1)[0]; j=joint(e[0]-1.5*math.sin(a1),e[1]+1.5*math.cos(a1),a1+math.pi/2)
        floor(bg,.7,wall=False); world(.42); area((-16,10,24),(0,0,0),9,5200,'#fff4e8'); area((16,-8,14),(0,0,0),12,1100,'#e9efff'); cam((0,-20,42),(0,-.2,0),62 if w>h else 78); return
    if name=='two':
        wire(straight(-22,22,.6,1.35,2.6),GRAPE,'a'); wire(straight(-22,22,-5.2,1.35,.66),TOMATO,'b'); floor(MINT,.7,wall=False); world(.42); area((-14,12,22),(0,0,0),8,4600,'#fff4e8'); area((14,-10,14),(0,0,0),12,900,'#e9efff'); cam((0,-22,44),(0,.6,0),150); return
    if name=='macro':
        wire(straight(-20,20,0,1.45,.64),COBALT); floor(LILAC,.7); world(.36); area((-10,6,12),(0,0,1),5,1500,'#fff4e8'); area((12,-8,6),(0,0,1),6,380,'#e9efff'); cam((-5,-12,8.5),(0,.2,2.6),74,f=3.2,focus=(-.8,-1.4,2)); return
def canim(w,h,spl,out,k):
    """6 s at 24 fps, four colours: the curl is pulled, let go and springs back"""
    setup(w,h,spl); S.cycles.max_bounces=4; S.cycles.denoising_use_gpu=True; S.cycles.denoising_prefilter='FAST'; S.cycles.use_adaptive_sampling=False; os.makedirs(out,exist_ok=True)
    f=floor(PINK,.7); world(.42); area((-14,8,20),(0,0,0),8,3900,'#fff4e8'); area((15,-9,12),(0,0,0),10,800,'#e9efff'); cam((0,-34,24),(0,0,1.2),66)
    fb=f.data.materials[0].node_tree.nodes['Principled BSDF'].inputs['Base Color']; N=26; LT=math.hypot(2*math.pi*1.55,.66); o=None
    for fr in range(144):
        fp=os.path.join(out,'%04d.png'%fr)
        if fr%k or os.path.exists(fp): continue
        q=fr//36; t=(fr%36)/24; bg,col=((PINK,COBALT),(BUTTER,TOMATO),(MINT,GRAPE),(LILAC,CREAM))[q]
        if t<.62: x=t/.62; e=x*x*(3-2*x)
        else: x=t-.62; e=math.exp(-x*4.6)*math.cos(x*17)
        p=.665+max(e*.62,-.03 if e<0 else 0)+(0 if e>=0 else 0); R=math.sqrt(max(LT*LT-p*p,1))/(2*math.pi); half=N*p/2; sw=(.35*e if t>.62 else 0)
        path=[(-24,0,.2,0,p),(-half-2.2,0,.15,0,p),(-half-1,0,.1,.0,p)]+[(-half+2*half*i/60,sw*math.sin(math.pi*i/60)*2,0,R,p) for i in range(61)]+[(half+1,0,.1,0,p),(half+2.2,0,.15,0,p),(24,0,.2,0,p)]
        if o: bpy.data.objects.remove(o)
        o,_=wire(path,col); fb.default_value=hexc(bg); S.render.filepath=fp; bpy.ops.render.render(write_still=True)
if A[0]=='anim': canim(int(A[1]),int(A[2]),int(A[3]),A[4],int(A[5]))
else: n,w,h,spl=A[0],int(A[1]),int(A[2]),int(A[3]); setup(w,h,spl); coilshot(n,w,h); S.render.filepath=A[4]; bpy.ops.render.render(write_still=True)
