"""Dimple desk lamp, built in code. Uses the helpers in pad.py. 1 unit = 1 cm.
blender -b -P lamp.py -- family|one-<colour>|top <w> <h> <samples> <out> | anim|reel <w> <h> <samples> <folder> <step> [offset]"""
import sys, os
_a=sys.argv[sys.argv.index('--')+1:]; sys.argv=sys.argv[:sys.argv.index('--')+1]+['lib']; _h=os.path.dirname(os.path.abspath(__file__))
exec(compile(open(os.path.join(_h,'pad.py')).read(),os.path.join(_h,'pad.py'),'exec')); A=_a
COL={'milk':('#ece4d4','#d9c7ab'),'tomato':('#df3f22','#e7a58f'),'fern':('#2f6447','#a9bf9f'),'plum':('#4c2346','#b795b4')}  # body, paper
N=144
def lathe(name,prof,sharp=40):
    rg=[[(r*math.cos(2*math.pi*j/N),r*math.sin(2*math.pi*j/N),z) for j in range(N)] for r,z in prof]; return loft(name,rg,sharp=sharp)
def arc(cx,cz,rx,rz,a0,a1,n=14): return [(cx+rx*math.cos(math.radians(a0+(a1-a0)*i/n)),cz+rz*math.sin(math.radians(a0+(a1-a0)*i/n))) for i in range(n+1)]
def top(r,press):
    """height of the cap at radius r: a soft dome with a dimple pressed into the middle"""
    x=min(r/6.5,1); d=1.3+press*.75; return 7.0+4.4*(1-x**2.7)**(1/2.1)-d*math.exp(-(r/(1.75))**2.6)
def capprof(press): 
    u=[(2.3,5.55),(4.6,5.6)]+arc(4.6,7.0,1.9,1.4,-90,-4,18)
    return u+[(6.5*math.sin(math.radians(a)),top(6.5*math.sin(math.radians(a)),press)) for a in [90-90*i/64 for i in range(1,64)]]+[(.02,top(0,press))]
def glow(name,L):
    m=mat(name,'#f6ead6',.38,bev=0,coat=.25,spec=.4); n=m.node_tree.nodes; l=m.node_tree.links; p=n['Principled BSDF']
    g=n.new('ShaderNodeNewGeometry'); s=n.new('ShaderNodeSeparateXYZ'); l.new(g.outputs['Position'],s.inputs[0])
    r=n.new('ShaderNodeMapRange'); r.inputs[1].default_value=5.4; r.inputs[2].default_value=11.4; r.inputs[3].default_value=1.0; r.inputs[4].default_value=.42; l.new(s.outputs[2],r.inputs[0])
    q=n.new('ShaderNodeMath'); q.operation='MULTIPLY'; q.name='LV'; l.new(r.outputs[0],q.inputs[0]); q.inputs[1].default_value=L
    v=n.new('ShaderNodeCombineXYZ'); tc=n.new('ShaderNodeTexCoord'); so=n.new('ShaderNodeSeparateXYZ'); l.new(tc.outputs['Object'],so.inputs[0]); l.new(so.outputs[0],v.inputs[0]); l.new(so.outputs[1],v.inputs[1]); ln=n.new('ShaderNodeVectorMath'); ln.operation='LENGTH'; l.new(v.outputs[0],ln.inputs[0])
    dm=n.new('ShaderNodeMapRange'); dm.interpolation_type='SMOOTHSTEP'; dm.inputs[1].default_value=.4; dm.inputs[2].default_value=2.2; dm.inputs[3].default_value=.52; dm.inputs[4].default_value=1; l.new(ln.outputs['Value'],dm.inputs[0])
    z=n.new('ShaderNodeMath'); z.operation='MULTIPLY'; l.new(q.outputs[0],z.inputs[0]); l.new(dm.outputs[0],z.inputs[1]); l.new(z.outputs[0],p.inputs['Emission Strength'])
    c=n.new('ShaderNodeMix'); c.data_type='RGBA'; c.inputs[6].default_value=hexc('#ff8a34'); c.inputs[7].default_value=hexc('#ffc987'); l.new(r.outputs[0],c.inputs[0]); l.new(c.outputs[2],p.inputs['Emission Color']); return m
def lamp(col,L=1.6,x=0,y=0,press=0,k=1):
    root=bpy.data.objects.new('lamp',None); S.collection.objects.link(root)
    body=lathe('body',[(4.0,0)]+arc(4.25,.55,.75,.55,-90,0,8)+[(4.93,1.6),(4.6,2.9),(3.9,3.9),(3.1,4.6),(2.75,5.0),(2.7,5.35)]); setm(body,mat('b'+col,COL[col][0],.24,coat=.5,bev=0))
    # smooth the pot's side
    m=body.modifiers.new('s','SUBSURF'); m.levels=m.render_levels=1
    ring=lathe('ring',[(2.74,5.3),(2.95,5.32),(2.98,5.42),(2.95,5.52),(2.7,5.56)]); setm(ring,mat('ring','#c79a5a',.22,1,bev=0))
    cap=lathe('cap',capprof(press),60); setm(cap,glow('g'+col,L)); foot=cyl('foot',3.8,-.02,.12); setm(foot,mat('foot','#222222',.7))
    d=bpy.data.lights.new('pool','AREA'); d.shape='DISK'; d.size=11; d.energy=L*150; d.color=hexc('#ffb060')[:3]; o=bpy.data.objects.new('pool',d); S.collection.objects.link(o); o.location=(0,0,5.35); o.visible_camera=False; o.visible_glossy=False
    for q in (body,ring,cap,foot,o): q.parent=root
    root.location=(x,y,0); root.scale=(k,)*3; return dict(root=root,cap=cap,pool=d,g=cap.data.materials[0],body=body)
def level(P,L): P['g'].node_tree.nodes['LV'].inputs[1].default_value=L; P['pool'].energy=L*150
def press(P,v):
    pr=capprof(v); co=[]
    for r,z in pr:
        for j in range(N): co+= [r*math.cos(2*math.pi*j/N),r*math.sin(2*math.pi*j/N),z]
    P['cap'].data.vertices.foreach_set('co',co); P['cap'].data.update()
def dusk(w=.10,k=1): world(w,'#8f9ad6'); area((-16,4,22),(0,0,3),9,700*k,'#aab6ff'); area((14,12,14),(0,0,4),8,420*k,'#ffc6a0')
def lshot(n,w,h):
    if n=='family':
        lamp('tomato',1.7,-10.6,2.6); lamp('milk',1.7,.6,-3.2); lamp('fern',1.7,12,3.4); floor('#a87683',.6); dusk(.26,1.9); cam((1,-46,27),(.7,.4,4.9),45,f=5,focus=(.6,-7,8)); return
    if n=='top': lamp('plum',1.5); floor('#a580a0',.6); dusk(.24,1.7); cam((3,-17,24),(0,.2,7.2),40,f=3,focus=(0,-1.5,10.8)); return
    c=n.split('-')[1]; lamp(c,1.5); floor(COL[c][1],.65); dusk(.34,2.2); cam((0,-40,17),(0,0,5.6),70 if w>=h else 78)
def ss(x): x=max(0,min(1,x)); return x*x*(3-2*x)
def lanim(kind,w,h,spl,out,k,off):
    """6 s at 24 fps: four presses. Each one pushes the dimple in, then the light steps up, or off"""
    setup(w,h,spl); S.cycles.max_bounces=4; S.cycles.denoising_use_gpu=True; S.cycles.denoising_prefilter='FAST'; S.cycles.use_adaptive_sampling=False; os.makedirs(out,exist_ok=True)
    P=lamp('tomato' if kind=='anim' else 'milk',0); f=floor('#7b5570' if kind=='anim' else '#93604f',.6); dusk(.2,1.6)
    if kind=='anim': cam((0,-36,25),(0,0,5.5),46)
    else: cam((0,-34,23),(0,0,4.9),80)
    LV=[0,.28,.85,2.0,0]
    for fr in range(off,144,k):
        fp=os.path.join(out,'%04d.png'%fr)
        if os.path.exists(fp): continue
        q=fr//36; t=(fr%36)/24
        press_=ss((t-.30)/.10)*(1-ss((t-.46)/.10)) if t<.6 else -.22*math.exp(-(t-.6)*7)*math.cos((t-.6)*22+1.57)
        e=ss((t-.40)/(.22 if q<3 else .45)); press(P,press_); level(P,LV[q]+(LV[q+1]-LV[q])*e)
        S.render.filepath=fp; bpy.ops.render.render(write_still=True)
if A[0] in('anim','reel'): lanim(A[0],int(A[1]),int(A[2]),int(A[3]),A[4],int(A[5]),int(A[6]) if len(A)>6 else 0)
else: n,w,h,spl=A[0],int(A[1]),int(A[2]),int(A[3]); setup(w,h,spl); lshot(n,w,h); S.render.filepath=A[4]; bpy.ops.render.render(write_still=True)
