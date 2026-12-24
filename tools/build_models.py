"""Neon Haul models. Rebuild:  Blender -b --factory-startup --python-exit-code 1 -P tools/build_models.py [-- previewdir]
All coordinates here are GAME space: x right, y up, z = nose/forward. Each asset becomes one mesh per material, named asset__material."""
import sys, os, math
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,HERE)
from bl_kit import *
OUT=os.path.join(HERE,'..','assets'); PREV=sys.argv[sys.argv.index('--')+1] if '--' in sys.argv else None
B=lambda p:Vector((p[0],-p[2],p[1]))
MATS=dict(steel=('#a9b0b8',.35,1),paint=('#5b6f8a',.3,.7),glass=('#0a0f16',.05,.2),trim=('#ffffff',.6,.3),light=('#ffffff',.5,0),accent=('#3ef3ff',.5,0),head=('#f4faff',.5,0),tail=('#ff1020',.5,0),beacon=('#ffa030',.5,0))
BLK='#101216'; GRY='#2b2f36'; RUB='#0b0b0c'; MET='#6b727c'; AMB='#d9791c'
class Asset:
    def __init__(s,name): s.name=name; s.p={}
    def add(s,o,m,col='#ffffff',ang=32):
        o.data.materials.clear(); em={'light':col,'head':'#f4faff','tail':'#ff1020','accent':'#3ef3ff','beacon':'#ffa030'}.get(m)
        c,r,me=MATS[m]; o.data.materials.append(mat(m,c,r,me,emit=em if m!='light' else None,vcol=m in('trim','light')))
        smooth_(o,ang); paint(o,lambda p,n:col); s.p.setdefault(m,[]).append(o); return o
    def box(s,m,size,at,col='#ffffff',bev=0,rot=None):
        o=box('b',(size[0],size[2],size[1]),(0,0,0),bevel=bev)
        if rot: # game-space euler
            e=Matrix.Rotation(rot[0],4,'X')@Matrix.Rotation(-rot[2],4,'Y')@Matrix.Rotation(rot[1],4,'Z'); o.data.transform(e)
        o.data.transform(Matrix.Translation(B(at))); return s.add(o,m,col)
    def tube(s,m,pts,r,col='#ffffff',seg=8,flat=1.):
        return s.add(tube('t',[B(p) for p in pts],r if isinstance(r,(list,tuple)) else [r]*len(pts),None,seg,flat=flat),m,col,40)
    def cyl(s,m,a,b,r,col='#ffffff',seg=16,r2=None): return s.tube(m,[a,b],[r,r2 if r2 is not None else r],col,seg)
    def ring(s,m,at,R,r,axis='z',col='#ffffff',seg=20,ms=5):
        bpy.ops.mesh.primitive_torus_add(major_radius=R,minor_radius=r,major_segments=seg,minor_segments=ms); o=bpy.context.object
        o.data.transform({'y':Matrix.Identity(4),'z':Matrix.Rotation(math.pi/2,4,'X'),'x':Matrix.Rotation(math.pi/2,4,'Y')}[axis]); o.data.transform(Matrix.Translation(B(at))); return s.add(o,m,col,60)
    def ball(s,m,r,at,sc=(1,1,1),col='#ffffff',sub=2): return s.add(ball('s',r,B(at),(1,1,1),sub=sub) if sc==(1,1,1) else _ball(r,at,sc,sub),m,col,60)
    def rings(s,m,R,col='#ffffff',bev=0,cuts=None,ang=32,close=True):
        """R: list of closed point loops (same count) in game space."""
        n=len(R[0]); v=[B(p) for r in R for p in r]; f=[(i*n+k,i*n+(k+1)%n,(i+1)*n+(k+1)%n,(i+1)*n+k) for i in range(len(R)-1) for k in range(n)]
        if close: f+=[tuple(range(n))[::-1],tuple(range((len(R)-1)*n,len(R)*n))]
        o=mesh('h',v,f); bm=bmesh.new(); bm.from_mesh(o.data); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bm.to_mesh(o.data); bm.free()
        if cuts:
            for (z,y,r,x0,x1) in cuts:
                for sg in(-1,1):
                    c=tube('c',[B((sg*x0,y,z)),B((sg*x1,y,z))],[r,r],None,20); mod(o,'BOOLEAN',object=c,operation='DIFFERENCE',solver='EXACT'); bpy.data.objects.remove(c)
        if bev: mod(o,'BEVEL',width=bev,segments=2,limit_method='ANGLE',angle_limit=math.radians(28),harden_normals=False)
        return s.add(o,m,col,ang)
    def hull(s,m,sec,**k): # sec: [(z,[(halfwidth,y)...bottom to top])]
        return s.rings(m,[[(w,y,z) for w,y in h]+[(-w,y,z) for w,y in reversed(h)] for z,h in sec],**k)
    def plan(s,m,lay,**k): # lay: [(y,[(x,z)... right half, front to back])]
        return s.rings(m,[[(x,y,z) for x,z in h]+[(-x,y,z) for x,z in reversed(h) if x>1e-6] for y,h in lay],**k)
    def done(s,ao_=.75,dist=.9):
        fin=[]
        for m,l in s.p.items(): fin.append(join(f'{s.name}__{m}',l))
        if ao_: ao([o for o in fin if not o.name.endswith(('light','head','tail','accent','beacon'))],ao_,dist,20)
        print('ASSET',s.name,sum(len(p.vertices)-2 for o in fin for p in o.data.polygons)); return fin
def _ball(r,at,sc,sub):
    o=ball('s',r,(0,0,0),(sc[0],sc[2],sc[1]),sub=sub); o.data.transform(Matrix.Translation(B(at))); return o
def both(f):
    for s in(-1,1): f(s)

# ------------------------------------------------------------------ hero truck: a cab-forward night hauler
def truck():
    a=Asset('truck')
    cutF=[(1.78,-.5,.57,.62,1.2)]; cutR=[(-1.78,-.5,.57,.62,1.2)]
    full=[(.78,-.40),(.955,-.30),(1.0,.02),(.985,.30),(.90,.50)]
    a.hull('steel',[(2.98,[(.55,-.26),(.72,-.2),(.80,.02),(.76,.2),(.62,.29)]),(2.88,[(.70,-.36),(.88,-.27),(.94,.02),(.91,.27),(.80,.40)]),(2.62,[(.76,-.40),(.945,-.30),(.99,.02),(.97,.30),(.88,.49)]),(2.3,full),(.02,full)],bev=.022,cuts=cutF)
    low=[(.78,-.40),(.93,-.30),(.97,-.02),(.965,.16),(.93,.27)]
    a.hull('trim',[(.02,low),(-2.72,low),(-2.86,[(.72,-.30),(.86,-.22),(.90,-.02),(.90,.14),(.86,.25)])],col=GRY,bev=.02,cuts=cutR)
    # cab glass + roof
    def lay(y,zf,zr,hw,ch): return (y,[(0,zf),(hw*.62,zf-.03),(hw,zf-ch),(hw,zr+.08),(hw*.94,zr)])
    a.plan('glass',[lay(.485,2.50,.10,.885,.34),lay(.80,2.10,.12,.835,.32),lay(1.17,1.66,.16,.745,.28)],ang=20)
    a.plan('steel',[lay(1.13,1.78,.08,.775,.30),lay(1.19,1.76,.04,.80,.30),lay(1.26,1.60,.10,.74,.28),lay(1.285,1.40,.24,.62,.24)],bev=.012)
    for sg in(-1,1):
        a.tube('steel',[(sg*.90,.47,2.17),(sg*.85,.80,1.80),(sg*.76,1.16,1.40)],[.05,.042,.04],flat=.6)
        a.tube('steel',[(sg*.905,.47,.98),(sg*.86,.80,.96),(sg*.77,1.16,.92)],[.05,.045,.045],flat=.55)
        a.tube('steel',[(sg*.90,.47,.12),(sg*.84,.80,.14),(sg*.75,1.17,.17)],[.075,.07,.065])
        # doors: shut lines, handle, step, mirror on a double arm
        for z in(2.12,1.0): pass
        a.box('trim',(.012,.62,.016),(sg*1.0,.17,1.06),BLK); a.box('trim',(.012,.40,.016),(sg*.995,.28,2.06),BLK) if False else None
        a.box('trim',(.03,.035,.2),(sg*1.0,.31,.80),MET,.008); a.box('trim',(.03,.035,.2),(sg*1.0,.31,1.24),MET,.008)
        a.box('trim',(.012,.62,.016),(sg*1.0,.17,.24),BLK)
        a.tube('trim',[(sg*.9,.62,2.02),(sg*1.14,.70,2.10)],.018,BLK); a.tube('trim',[(sg*.86,.84,1.80),(sg*1.14,.86,2.08)],.018,BLK)
        a.box('trim',(.07,.34,.17),(sg*1.16,.78,2.10),BLK,.03); a.box('accent',(.012,.2,.02),(sg*1.2,.78,2.17))
        # stacked round lanterns in deep bezels: the face of the truck
        for y,r in((.155,.118),(-.105,.088)):
            a.cyl('trim',(sg*.655,y,2.80),(sg*.655,y,3.005),r+.034,BLK,20); a.cyl('head',(sg*.655,y,3.0),(sg*.655,y,3.014),r*.80,seg=20); a.ring('accent',(sg*.655,y,3.008),r*1.02,.011,'z')
        # wheel-arch eyebrows
        for zc in(1.78,-1.78):
            pts=[(sg*1.0,-.5+math.sin(t)*.585,zc+math.cos(t)*.585) for t in [math.pi*(.04+.92*k/10) for k in range(11)]]
            a.tube('trim',pts,.045,BLK,6)
            a.box('trim',(.30,.26,.03),(sg*.84,-.46,zc-.63),RUB)
        # battery pack between the axles with cooling fins and a charge slit
        a.box('trim',(.16,.27,2.06),(sg*.95,-.35,0),'#1a1d23',.03)
        for k in range(9): a.box('trim',(.03,.2,.035),(sg*1.035,-.37,-.88+k*.13),MET)
        a.box('accent',(.016,.024,.72),(sg*1.034,-.30,.60)); a.box('beacon',(.016,.05,.10),(sg*1.034,-.42,.92))
        # amber livery slash on the door
        a.rings('trim',[[(sg*x,.06,1.02),(sg*x,.20,1.02),(sg*x,.20,.62),(sg*x,.06,.48)] for x in(.985,1.006)],col=AMB)
        a.rings('trim',[[(sg*x,.06,.40),(sg*x,.20,.54),(sg*x,.20,.46),(sg*x,.06,.32)] for x in(.985,1.006)],col=AMB)
        # stake bed: posts and rails instead of solid walls
        for z in(-.20,-.98,-1.78,-2.62): a.box('steel',(.07,.42,.10),(sg*.90,.46,z),bev=.015)
        a.tube('steel',[(sg*.90,.68,-.12),(sg*.90,.68,-2.74)],.042); a.box('steel',(.045,.12,2.6),(sg*.91,.44,-1.42),bev=.012); a.box('trim',(.05,.05,2.6),(sg*.905,.565,-1.42),BLK)
        # rear lamp towers and boost nozzles
        a.box('trim',(.17,.52,.12),(sg*.86,.32,-2.84),BLK,.03)
        for y in(.18,.32,.46): a.box('tail',(.11,.075,.02),(sg*.86,y,-2.905))
        a.cyl('trim',(sg*.52,-.16,-2.62),(sg*.52,-.16,-2.96),.10,MET,14,.125); a.cyl('trim',(sg*.52,-.16,-2.9),(sg*.52,-.16,-2.962),.10,BLK,14); a.ring('accent',(sg*.52,-.16,-2.965),.085,.012,'z')
    # nose: slatted cooler, chevron badge, bumper and tube guard
    a.box('trim',(.92,.34,.05),(0,.03,2.965),BLK,.015)
    for k in range(7): a.box('trim',(.028,.28,.03),(-.39+k*.13,.03,2.995),MET)
    for sg in(-1,1): a.box('beacon',(.17,.03,.02),(sg*.062,.03,3.018),rot=(0,0,sg*.7))
    a.box('head',(.90,.022,.02),(0,.235,2.965)); a.box('trim',(1.62,.15,.20),(0,-.35,2.88),'#1a1d23',.04)
    a.tube('trim',[(-.72,-.36,2.96),(-.74,-.1,3.08),(-.42,-.17,3.12),(.42,-.17,3.12),(.74,-.1,3.08),(.72,-.36,2.96)],.032,MET)
    both(lambda s:a.tube('trim',[(s*.30,-.36,2.95),(s*.30,-.17,3.11)],.028,MET))
    # wiper, roof lamp pod, marker lamps, whip aerial
    both(lambda s:a.tube('trim',[(s*.10,.50,2.50),(s*.46,.74,2.17)],.010,BLK,5))
    a.box('trim',(1.16,.10,.20),(0,1.31,1.28),BLK,.03)
    for x in(-.42,-.14,.14,.42): a.cyl('trim',(x,1.33,1.26),(x,1.33,1.40),.075,BLK,14); a.cyl('head',(x,1.33,1.395),(x,1.33,1.405),.052,seg=14)
    for x in(-.6,.6): a.box('beacon',(.14,.05,.09),(x,1.27,.36),bev=.015)
    a.box('beacon',(.9,.03,.05),(0,1.20,.055)); a.tube('trim',[(.62,1.26,.2),(.66,1.75,.02),(.68,2.15,-.2)],[.012,.008,.005],BLK,5)
    # behind the cab: cooling stack, spare wheel, hoop
    a.box('trim',(.42,.62,.24),(-.56,.62,-.10),'#1a1d23',.03)
    for k in range(5): a.box('trim',(.36,.03,.03),(-.56,.42+k*.1,-.225),MET)
    a.cyl('trim',(-.56,.92,-.10),(-.56,1.22,-.10),.075,MET,12); a.ring('accent',(-.56,1.215,-.10),.07,.010,'y')
    a.cyl('trim',(.42,.70,-.04),(.42,.70,-.24),.36,RUB,22); a.cyl('trim',(.42,.70,-.22),(.42,.70,-.26),.22,MET,8)
    a.tube('trim',[(-.88,.30,-.34),(-.87,.95,-.33),(-.74,1.12,-.32),(.74,1.12,-.32),(.87,.95,-.33),(.88,.30,-.34)],.04,BLK)
    # bed floor, load rails, tailgate
    a.box('trim',(1.74,.04,2.5),(0,.29,-1.50),'#15171c')
    for k in range(7): a.box('trim',(.05,.02,2.46),(-.72+k*.24,.318,-1.50),MET)
    a.box('steel',(1.5,.32,.06),(0,.44,-2.80),bev=.015); a.box('trim',(1.3,.05,.03),(0,.52,-2.84),BLK); a.box('trim',(1.3,.05,.03),(0,.38,-2.84),BLK); a.box('trim',(.30,.05,.04),(0,.60,-2.82),MET,.01)
    a.box('tail',(1.42,.022,.02),(0,.29,-2.86)); a.box('trim',(1.66,.15,.16),(0,-.30,-2.86),'#1a1d23',.03); a.box('trim',(.46,.13,.02),(0,.10,-2.875),'#c9b06a',.006)
    # interior: dash with screens, wheel, two seats and the courier at the wheel
    a.box('trim',(1.5,.16,.34),(0,.52,2.0),'#15171c',.04); a.box('light',(.34,.11,.02),(-.10,.62,1.86),'#1fa7c8',rot=(-.4,0,0)); a.box('light',(.2,.08,.02),(.42,.60,1.86),'#c8641f',rot=(-.4,0,0))
    a.ring('trim',(.40,.66,1.70),.15,.018,'z',BLK)
    for x in(-.40,.40): a.box('trim',(.46,.44,.13),(x,.70,.70),'#3a2a24',.05); a.box('trim',(.26,.14,.10),(x,.98,.70),'#3a2a24',.04)
    a.ball('trim',.20,(.40,.68,.92),(1,1.15,.75),'#39414f'); a.ball('trim',.115,(.40,.95,1.0),col='#a5765a'); a.ball('trim',.124,(.40,.985,.985),(1,.75,1),AMB); a.box('trim',(.18,.02,.12),(.40,.975,1.12),AMB)
    a.done(.7,.7)
    w=Asset('wheel') # axis = x, radius .43, outer side = +x
    prof=[(-.17,.36),(-.165,.41),(-.12,.43),(.12,.43),(.165,.41),(.17,.35),(.14,.30)]
    w.tube('trim',[(x+i*1e-5,0,0) for i,(x,r) in enumerate(prof)],[r for x,r in prof],RUB,30)
    for k in range(30):
        t=2*math.pi*k/30
        for x,o in((-.09,0),(.09,.5)): u=t+o*2*math.pi/30; w.box('trim',(.13,.028,.036),(x,math.cos(u)*.430,math.sin(u)*.430),'#141416',rot=(u,0,0))
    w.cyl('trim',(-.12,0,0),(.13,0,0),.30,'#17191e',24); w.ring('trim',(.165,0,0),.305,.018,'x',MET,28)
    for k in range(5):
        t=2*math.pi*k/5
        for d in(-.13,.13): w.tube('trim',[(.17,math.cos(t+d*.5)*.06,math.sin(t+d*.5)*.06),(.165,math.cos(t+d)*.29,math.sin(t+d)*.29)],[.028,.020],MET,6)
    w.cyl('trim',(.12,0,0),(.20,0,0),.075,BLK,10); w.cyl('accent',(.2,0,0),(.204,0,0),.032,seg=10); w.ring('accent',(.172,0,0),.268,.007,'x',seg=30,ms=4)
    w.done(.6,.25)
    c=Asset('crate'); c.box('trim',(1.2,.5,.9),(0,0,0),'#23303a',.04)
    for x in(-.5,0,.5): c.box('trim',(.09,.54,.94),(x,0,0),MET,.012)
    for y in(-.23,.23): c.box('trim',(1.24,.06,.94),(0,y,0),'#11151a',.012)
    both(lambda s:(c.box('accent',(.3,.05,.012),(-.25,.05,s*.462)),c.box('trim',(.26,.2,.012),(.25,.0,s*.458),AMB)))
    c.done(.6,.4)

# ------------------------------------------------------------------ road cars
def wheels(a,z,r=.33,x=.80,w=.22,hub=MET):
    for zc in z:
        for s in(-1,1): a.cyl('trim',(s*(x-w/2),r,zc),(s*(x+w/2),r,zc),r,RUB,14); a.cyl('trim',(s*(x+w/2-.02),r,zc),(s*(x+w/2+.012),r,zc),r*.6,hub,7)
def lamps(a,f,r,W='#fff2dc',T='#ff0d16'): # ((x,y,z),(w,h))
    for (p,s) in f: both(lambda g:a.box('light',(s[0],s[1],.05),(g*p[0],p[1],p[2]),W))
    for (p,s) in r: both(lambda g:a.box('light',(s[0],s[1],.05),(g*p[0],p[1],p[2]),T))
def cars():
    a=Asset('car0') # Halo fastback
    S=lambda w,b,t,sh:[(w*.86,b),(w,b+.09),(w*1.0,(b+t)/2),(w*.96,t-.06),(w*sh,t)]
    a.hull('paint',[(2.18,S(.72,.26,.56,.8)),(2.05,S(.86,.2,.66,.85)),(1.2,S(.90,.18,.78,.86)),(-1.2,S(.92,.18,.86,.86)),(-2.02,S(.88,.24,.88,.86)),(-2.2,S(.78,.34,.82,.86))],bev=.02,cuts=[(1.38,.33,.41,.52,1.2),(-1.36,.33,.41,.52,1.2)])
    a.plan('glass',[(.80,[(0,1.05),(.6,1.0),(.77,.7),(.76,-1.5),(.6,-1.9)]),(1.30,[(0,.12),(.42,.1),(.56,-.05),(.54,-.95),(.42,-1.05)])],ang=20)
    a.plan('paint',[(1.28,[(0,.16),(.44,.13),(.585,-.05),(.565,-.98),(.44,-1.1)]),(1.345,[(0,0),(.36,-.02),(.46,-.12),(.45,-.86),(.36,-.95)])],bev=.01)
    wheels(a,(1.38,-1.36)); lamps(a,[((.56,.54,2.16),(.36,.05))],[((.45,.74,-2.2),(.72,.05))]); a.box('trim',(1.3,.12,.06),(0,.32,2.15),BLK); both(lambda s:a.box('trim',(.16,.08,.12),(s*.92,.92,.62),BLK,.02)); a.done(.7,.6)
    a=Asset('car1') # Pebble city pod
    a.hull('paint',[(1.62,S(.60,.3,.66,.75)),(1.45,S(.78,.2,.86,.8)),(.9,S(.84,.18,.98,.86)),(-1.1,S(.84,.18,1.0,.86)),(-1.52,S(.76,.24,.94,.84)),(-1.62,S(.62,.36,.84,.82))],bev=.04,cuts=[(1.0,.3,.38,.46,1.2),(-1.02,.3,.38,.46,1.2)])
    a.plan('glass',[(.93,[(0,1.32),(.55,1.25),(.76,.9),(.76,-1.1),(.58,-1.4)]),(1.35,[(0,.95),(.46,.9),(.66,.62),(.66,-.86),(.5,-1.1)]),(1.62,[(0,.45),(.36,.42),(.52,.25),(.52,-.55),(.4,-.7)])],ang=30)
    a.plan('paint',[(1.58,[(0,.55),(.42,.5),(.57,.3),(.57,-.6),(.44,-.78)]),(1.68,[(0,.3),(.3,.28),(.4,.14),(.4,-.42),(.3,-.52)])],bev=.02)
    both(lambda s:a.tube('paint',[(s*.80,.95,.05),(s*.70,1.35,.03),(s*.55,1.62,0)],.035)); wheels(a,(1.0,-1.02),.30,.74,.2)
    for s in(-1,1): a.cyl('light',(s*.5,.70,1.52),(s*.5,.70,1.60),.105,'#fff2dc',14); a.cyl('light',(s*.55,.78,-1.52),(s*.55,.78,-1.62),.085,'#ff0d16',12)
    a.done(.7,.6)
    a=Asset('car2') # Vapor Cab taxi, tall with roof sign and running boards
    a.hull('paint',[(2.14,S(.70,.34,.80,.82)),(2.0,S(.84,.24,.92,.86)),(1.0,S(.88,.2,1.0,.88)),(-1.7,S(.88,.2,1.04,.9)),(-2.06,S(.82,.28,.98,.88)),(-2.14,S(.72,.4,.88,.86))],bev=.03,cuts=[(1.4,.35,.44,.5,1.2),(-1.36,.35,.44,.5,1.2)])
    a.plan('glass',[(.97,[(0,1.05),(.62,1.0),(.79,.75),(.79,-1.75),(.66,-1.88)]),(1.56,[(0,.55),(.55,.5),(.68,.3),(.68,-1.5),(.56,-1.62)])],ang=20)
    a.plan('paint',[(1.53,[(0,.62),(.56,.57),(.705,.34),(.705,-1.54),(.58,-1.68)]),(1.63,[(0,.4),(.46,.37),(.58,.18),(.58,-1.36),(.48,-1.48)])],bev=.02)
    for z in(.0,-.95): both(lambda s:a.box('paint',(.05,.6,.09),(s*.745,1.26,z),bev=.01,rot=(0,0,s*.18)))
    a.box('light',(.62,.17,.22),(0,1.74,-.4),'#ffb021'); a.box('trim',(.7,.05,.3),(0,1.65,-.4),BLK)
    for k in range(9): both(lambda s:a.box('trim',(.012,.07,.09),(s*.892,.66+(k%2)*.075,-1.0+k*.2),'#e8c22a'))
    wheels(a,(1.4,-1.36),.35,.78); lamps(a,[((.52,.72,2.12),(.26,.13))],[((.62,.8,-2.13),(.12,.24))]); a.box('trim',(.8,.2,.05),(0,.62,2.12),BLK); a.box('trim',(1.6,.12,.12),(0,.34,2.12),MET,.03); a.box('trim',(1.6,.12,.12),(0,.34,-2.12),MET,.03); a.done(.7,.6)
    a=Asset('car3') # Parcel van
    a.hull('paint',[(2.24,S(.72,.36,.84,.86)),(2.1,S(.86,.26,1.0,.9)),(1.75,S(.90,.22,1.14,.93)),(1.2,S(.91,.2,1.2,.95)),(-2.2,S(.91,.2,1.2,.95))],bev=.025,cuts=[(1.45,.36,.45,.5,1.2),(-1.4,.36,.45,.5,1.2)])
    a.plan('glass',[(1.1,[(0,1.92),(.6,1.87),(.80,1.6),(.80,.75),(.78,.7)]),(1.86,[(0,1.32),(.56,1.27),(.74,1.05),(.74,.75),(.72,.7)])],ang=20)
    a.box('paint',(1.80,1.36,3.02),(0,1.62,-.74),bev=.06); a.box('paint',(1.56,.10,.9),(0,1.92,.95),bev=.03)
    both(lambda s:(a.box('trim',(.012,.5,1.7),(s*.905,1.7,-.9),'#d9dee4'),a.box('light',(.014,.05,1.7),(s*.91,1.36,-.9),'#0f6f8a'),a.box('trim',(.012,.9,.02),(s*.905,1.55,.45),BLK),a.box('trim',(.1,.26,.12),(s*.98,1.32,1.5),BLK,.02)))
    a.box('trim',(.02,1.2,.02),(0,1.6,-2.255),BLK); a.box('trim',(.9,.22,.5),(0,2.4,-.6),GRY,.04)
    wheels(a,(1.45,-1.4),.36,.80); lamps(a,[((.6,.74,2.22),(.24,.1))],[((.82,1.0,-2.22),(.09,.42))]); a.box('trim',(1.74,.14,.12),(0,.32,-2.24),BLK,.02); a.done(.7,.7)

# ------------------------------------------------------------------ rivals: 0 Vesper, 1 Bolt-7, 2 Juno
def rivals():
    S=lambda w,b,t,sh:[(w*.88,b),(w,b+.08),(w*1.0,(b+t)/2),(w*.95,t-.05),(w*sh,t)]
    def common(a,z,r=.35):
        wheels(a,z,r,.86,.27,'#3a3f48')
        for zc in z: both(lambda s:a.ring('accent',(s*1.0,r,zc),r*.62,.012,'x',seg=18,ms=4))
    a=Asset('rival0') # low wedge with twin tail fins: a fox
    a.hull('paint',[(2.36,S(.60,.16,.34,.8)),(2.1,S(.84,.12,.46,.8)),(1.35,S(.93,.12,.66,.78)),(.4,S(.90,.12,.68,.8)),(-1.3,S(.97,.12,.80,.82)),(-2.1,S(.95,.2,.86,.84)),(-2.22,S(.86,.32,.80,.84))],bev=.018,cuts=[(1.42,.35,.43,.56,1.3),(-1.4,.35,.43,.56,1.3)])
    a.plan('glass',[(.62,[(0,1.35),(.44,1.24),(.68,.5),(.66,-.8),(.3,-1.7)]),(1.10,[(0,.15),(.30,.1),(.44,-.1),(.40,-.65),(.16,-.9)])],ang=20); a.plan('paint',[(1.08,[(0,.2),(.32,.13),(.46,-.1),(.42,-.68),(.17,-.95)]),(1.13,[(0,.02),(.22,0),(.32,-.14),(.3,-.56),(.12,-.75)])],bev=.008)
    both(lambda s:(a.rings('paint',[[(s*x,.80,-1.35),(s*(x+.10),1.28,-2.12),(s*(x+.10),1.28,-2.34),(s*x,.80,-2.15)] for x in(.78,.83)]),a.box('accent',(.03,.03,.24),(s*.905,1.29,-2.23)),a.box('light',(.34,.035,.05),(s*.62,.44,2.2),'#f3f8ff',rot=(0,s*.35,s*.25)),a.box('accent',(.02,.03,1.7),(s*.955,.22,0))))
    a.box('light',(1.6,.035,.04),(0,.78,-2.22),'#ff0d16'); a.box('trim',(1.4,.16,.1),(0,.36,-2.2),BLK); common(a,(1.42,-1.4)); a.done(.7,.6)
    a=Asset('rival1') # boxy bolt-on hatch with huge wing
    a.hull('paint',[(2.12,S(.76,.18,.72,.86)),(2.0,S(.90,.14,.80,.88)),(1.0,S(.90,.12,.88,.88)),(-1.95,S(.90,.12,.94,.9)),(-2.1,S(.82,.2,.9,.88))],bev=.02,cuts=[(1.36,.35,.43,.5,1.3),(-1.3,.35,.43,.5,1.3)])
    a.plan('glass',[(.86,[(0,.95),(.64,.92),(.78,.78),(.78,-1.72),(.7,-1.95)]),(1.32,[(0,.45),(.54,.42),(.66,.3),(.66,-1.5),(.6,-1.62)])],ang=20); a.plan('paint',[(1.30,[(0,.5),(.56,.46),(.68,.32),(.68,-1.56),(.62,-1.72)]),(1.38,[(0,.36),(.48,.34),(.58,.22),(.58,-1.44),(.52,-1.55)])],bev=.012)
    for zc in(1.36,-1.3): both(lambda s:a.box('trim',(.16,.12,1.06),(s*.93,.80,zc),GRY,.03))
    both(lambda s:(a.box('trim',(.04,.42,.2),(s*.6,1.55,-1.72),BLK),a.box('light',(.2,.16,.05),(s*.6,.58,2.1),'#f3f8ff'),a.box('light',(.2,.2,.05),(s*.62,.68,-2.1),'#ff0d16'),a.box('accent',(.02,.05,1.5),(s*.905,.24,0))))
    a.box('trim',(1.76,.05,.42),(0,1.78,-1.86),BLK,.015); a.box('accent',(1.76,.025,.03),(0,1.78,-2.08)); a.box('trim',(.5,.16,.6),(0,.92,1.4),BLK,.04); a.box('trim',(.8,.28,.05),(0,.42,2.1),BLK); common(a,(1.36,-1.3)); a.done(.7,.6)
    a=Asset('rival2') # long-nose retro coupe
    a.hull('paint',[(2.40,S(.50,.24,.56,.8)),(2.2,S(.74,.16,.70,.82)),(1.4,S(.88,.13,.80,.80)),(0,S(.84,.12,.80,.82)),(-1.35,S(.95,.12,.90,.80)),(-2.05,S(.80,.2,.76,.8)),(-2.22,S(.62,.32,.62,.8))],bev=.04,cuts=[(1.5,.35,.43,.5,1.3),(-1.35,.35,.43,.52,1.3)])
    a.plan('glass',[(.77,[(0,.45),(.52,.36),(.68,.1),(.62,-1.0),(.3,-1.75)]),(1.18,[(0,-.2),(.36,-.24),(.48,-.4),(.44,-.9),(.2,-1.15)])],ang=30); a.plan('paint',[(1.15,[(0,-.14),(.38,-.18),(.51,-.38),(.47,-.94),(.22,-1.22)]),(1.23,[(0,-.32),(.26,-.34),(.36,-.46),(.33,-.82),(.14,-.98)])],bev=.012)
    for s in(-1,1): a.cyl('light',(s*.46,.56,2.2),(s*.46,.56,2.35),.10,'#f3f8ff',14); a.cyl('light',(s*.42,.62,-2.0),(s*.42,.62,-2.2),.09,'#ff0d16',12); a.cyl('trim',(s*.9,.22,.8),(s*.9,.22,-.7),.06,MET,10); a.box('accent',(.02,.025,1.3),(s*.90,.34,0))
    a.box('accent',(.10,.012,1.1),(0,.815,1.2),rot=(.06,0,0)); a.ring('trim',(0,.42,2.38),.16,.02,'z',MET); common(a,(1.5,-1.35)); a.done(.7,.6)

# ------------------------------------------------------------------ air
def air():
    a=Asset('fly0') # lift taxi with four ducted fans
    a.plan('paint',[(-.42,[(0,1.7),(.45,1.5),(.62,.6),(.55,-1.5),(.3,-1.9)]),(-.05,[(0,2.05),(.6,1.75),(.84,.6),(.74,-1.6),(.42,-2.1)]),(.22,[(0,1.6),(.5,1.4),(.72,.5),(.62,-1.5),(.36,-1.9)])],ang=40)
    a.plan('glass',[(.18,[(0,1.45),(.42,1.25),(.62,.4),(.52,-1.0),(.3,-1.4)]),(.62,[(0,.6),(.24,.5),(.36,.1),(.3,-.6),(.16,-.8)])],ang=40)
    for z in(1.15,-1.2): both(lambda s:(a.cyl('trim',(s*1.45,-.12,z),(s*1.45,.10,z),.52,BLK,12),a.ring('light',(s*1.45,-.13,z),.40,.035,'y','#1ab4d8',12,3),a.tube('trim',[(s*.6,0,z),(s*1.2,0,z)],.07,GRY,5)))
    a.box('light',(.9,.06,.05),(0,.02,1.95),'#fff2e6'); a.box('light',(.9,.06,.05),(0,.05,-2.02),'#ff0d16'); a.box('light',(.5,.03,2.2),(0,-.43,-.1),'#1ab4d8'); a.done(.5,.6)
    a=Asset('fly1') # freight barge
    a.box('paint',(1.7,.9,4.0),(0,.1,-.5),bev=.12); a.plan('glass',[(-.1,[(0,2.4),(.5,2.2),(.7,1.4)]),(.5,[(0,1.9),(.42,1.8),(.6,1.4)])],ang=30); a.box('trim',(1.5,.5,.5),(0,-.05,1.5),GRY,.06)
    for z in(-1.9,-.6,.7): a.box('trim',(1.78,.98,.1),(0,.1,z),BLK)
    for z in(1.0,-2.0): both(lambda s:(a.box('trim',(.6,.35,1.1),(s*1.2,-.25,z),GRY,.08),a.box('light',(.4,.05,.8),(s*1.2,-.44,z),'#d85a1a')))
    a.box('light',(1.2,.07,.05),(0,-.2,2.15),'#fff2e6'); a.box('light',(1.3,.08,.05),(0,.4,-2.52),'#ff0d16'); both(lambda s:a.box('light',(.02,.4,1.6),(s*.86,.15,-.5),'#8a1a66')); a.done(.5,.6)
    a=Asset('drone') # warden: armoured eye between four ducts
    a.plan('trim',[(-.42,[(0,.8),(.4,.6),(.55,0),(.4,-.8),(.2,-1.1)]),(0,[(0,1.7),(.6,1.1),(.95,0),(.7,-1.2),(.3,-1.7)]),(.36,[(0,.9),(.4,.6),(.6,0),(.42,-.8),(.2,-1.2)])],col='#1b1e26',bev=.03,ang=25)
    a.cyl('trim',(0,0,1.2),(0,0,1.62),.40,BLK,18); a.ring('trim',(0,0,1.62),.40,.05,'z',MET); a.cyl('light',(0,0,1.60),(0,0,1.64),.26,'#ff2a1a',18); a.ball('light',.10,(0,0,1.66),col='#ffffff',sub=1)
    for x,z in((-1.5,-1.4),(1.5,-1.4),(-1.5,1.3),(1.5,1.3)):
        a.ring('trim',(x,.10,z),.66,.085,'y','#262a34',20,6); a.ring('light',(x,.02,z),.66,.02,'y','#8a1020',20,3); a.tube('trim',[(x*.3,.05,z*.35),(x*.62,.1,z*.62)],[.16,.09],GRY,6); a.cyl('trim',(x,-.05,z),(x,.18,z),.10,BLK,8)
        for k in range(3): t=k*2.094; a.box('trim',(1.1,.015,.09),(x,.14,z),'#3a3f48',rot=(.0,t/2,0))
    both(lambda s:(a.tube('trim',[(s*.35,-.35,.2),(s*.5,-.75,.5),(s*.38,-1.0,.75)],[.06,.045,.02],MET,6),a.box('trim',(.34,.10,.5),(s*.42,.40,-.1),BLK,.03),a.rings('trim',[[(s*x,.3,-.8),(s*x,.95,-1.6),(s*x,.95,-1.8),(s*x,.2,-1.5)] for x in(.28,.33)],col='#1b1e26')))
    a.cyl('trim',(0,-.35,0),(0,-.62,0),.26,BLK,14); a.cyl('light',(0,-.62,0),(0,-.63,0),.2,'#e8f0ff',14); a.done(.6,.6)

# ------------------------------------------------------------------ street dressing (front faces +z)
def props():
    a=Asset('lamp'); a.cyl('trim',(0,0,0),(0,.5,0),.24,GRY,6,.18); a.tube('trim',[(0,.4,0),(0,6.6,0),(0,8.0,.5),(0,8.55,1.7),(0,8.62,3.4)],[.12,.09,.085,.075,.06],GRY,5); a.tube('trim',[(0,6.4,0),(0,7.6,.95),(0,8.42,1.5)],.035,GRY,3)
    a.box('trim',(.62,.14,1.7),(0,8.56,4.1),GRY); a.box('trim',(.30,.42,.22),(0,1.5,.14),'#3a3f48'); a.box('trim',(.05,.5,.7),(0,5.0,.45),GRY); a.box('light',(.05,.07,.08),(0,1.62,.26),'#17c06a'); a.done(.5,.6)
    a=Asset('lamphead'); a.box('light',(.48,.05,1.5),(0,8.46,4.12)); a.done(0)
    a=Asset('ac') # unit cube footprint, 1 tall
    a.box('trim',(1,.86,1),(0,.5,0),'#5a6068'); a.box('trim',(.9,.1,.9),(0,.05,0),BLK)
    a.cyl('trim',(0,.92,0),(0,1.0,0),.38,'#30343a',10); a.cyl('trim',(0,.99,0),(0,1.003,0),.33,'#0c0d10',10)
    for k in range(4): a.box('trim',(.64,.012,.09),(0,1.0,0),'#7b828c',rot=(0,k*.785,0))
    for k in range(3): both(lambda s:a.box('trim',(.8,.09,.02),(0,.26+k*.2,s*.505),'#3c4047'))
    a.done(.6,.4)
    a=Asset('aerial') # 1 tall, unit radius about 1
    a.cyl('trim',(0,0,0),(0,1,0),.5,GRY,6,.2)
    for y,w in((.45,4),(.62,3.2),(.8,2.4)): a.box('trim',(w,.012,.4),(0,y,0),MET); a.box('trim',(.4,.012,w),(0,y+.03,0),MET)
    a.done(.3,.5)
    a=Asset('dish'); a.cyl('trim',(0,0,0),(0,1.2,0),.12,GRY,7); prof=[(.02,.0),(.5,.10),(.9,.34),(1.15,.62),(1.1,.62),(.85,.38),(.45,.16),(.02,.07)]
    o=tube('t',[(0,0,z+i*1e-5) for i,(r,z) in enumerate(prof)],[r for r,z in prof],None,18); o.data.transform(Matrix.Translation((0,0,1.25))@Matrix.Rotation(math.radians(55),4,'X')); a.add(o,'trim','#8b929c',40); a.done(.5,.6)
    a=Asset('stall') # night food cart
    a.box('trim',(2.8,.9,1.1),(0,.55,0),'#7a2417',.04); a.box('trim',(3.0,.07,1.4),(0,1.03,.06),'#9a7b52',.015)
    for k in range(9): a.box('trim',(.03,.7,.02),(-1.2+k*.3,.55,.56),'#4d150d')
    for x in(-1.35,1.35):
        for z in(-.5,.62): a.cyl('trim',(x,1.0,z),(x,2.45,z),.035,BLK,6)
    aw=['#c8322a','#e9dfc8']
    for k in range(8): a.rings('trim',[[(-1.6+k*.4,2.62,-.7),(-1.6+k*.4,2.66,-.7),(-1.6+k*.4,2.26,1.15),(-1.6+k*.4,2.02,1.16)],[(-1.2+k*.4,2.62,-.7),(-1.2+k*.4,2.66,-.7),(-1.2+k*.4,2.26,1.15),(-1.2+k*.4,2.02,1.16)]],col=aw[k%2])
    for x in(-1.1,-.35,.4,1.15): a.ball('light',.15,(x,1.82,.95),(1,1.2,1),'#ff5a1e',2); a.cyl('trim',(x,1.97,.95),(x,2.2,.95),.012,BLK,4)
    for x in(-.7,-.1): a.cyl('trim',(x,1.06,-.12),(x,1.42,-.12),.24,'#8b929c',16); a.cyl('trim',(x,1.42,-.12),(x,1.44,-.12),.21,'#c79a5a',14)
    for x in(.5,.78,1.06): a.cyl('trim',(x,1.06,.2),(x,1.15,.2),.07,'#e9e4d8',10,.12)
    a.box('trim',(.5,.32,.4),(.85,1.22,-.25),'#8b929c',.02); a.box('light',(2.6,.05,.05),(0,2.40,.0),'#ffd9a0'); a.box('light',(1.7,.34,.03),(0,.58,.585),'#c81e5a'); a.box('trim',(1.84,.46,.02),(0,.58,.572),BLK)
    for x in(-1.0,0,1.0): a.cyl('trim',(x,0,1.35),(x,.5,1.35),.04,MET,6); a.cyl('trim',(x,.5,1.35),(x,.57,1.35),.18,'#b03024',12)
    both(lambda s:a.cyl('trim',(s*1.0,.22,-.42),(s*1.0,.22,-.52),.22,RUB,12)); a.done(.7,.7)
    for i,(c,l,l2) in enumerate((('#123a5c','#1f8fd0','#e8f6ff'),('#6a1238','#d02a86','#ffe6f4'))):
        a=Asset(f'vend{i}'); a.box('trim',(1.1,1.95,.8),(0,1.0,0),c,.04); a.box('light',(.72,1.1,.02),(-.12,1.28,.405),l2 if i else '#bfe6f5'); a.box('light',(1.0,.16,.02),(0,1.88,.405),l)
        cols=['#c8322a','#e0a020','#2a8a4a','#2a5ac8','#d8d8d8','#8a2ac8']
        for r in range(4):
            a.box('trim',(.70,.02,.05),(-.12,.82+r*.27,.42),BLK)
            for k in range(6): a.cyl('trim',(-.41+k*.115,.84+r*.27,.435),(-.41+k*.115,1.0+r*.27,.435),.036,cols[(k+r*2+i)%6],7)
        a.box('trim',(.18,.5,.03),(.40,1.2,.41),BLK,.01); a.box('light',(.11,.09,.01),(.40,1.34,.428),'#17c06a'); a.box('trim',(.7,.2,.04),(-.1,.40,.40),BLK,.01); a.box('trim',(1.1,.08,.75),(0,.04,0),BLK); a.done(.6,.4)
    a=Asset('barrier'); a.hull('trim',[(.95,[(.30,0),(.30,.12),(.16,.34),(.10,.82)]),(-.95,[(.30,0),(.30,.12),(.16,.34),(.10,.82)])],col='#7d7a74',bev=.02)
    for k in range(4): both(lambda s:a.box('trim',(.02,.2,.24),(s*.135,.6,-.7+k*.46),'#d9791c' if k%2==0 else '#e6e2d8',rot=(0,0,s*.12)))
    for z in(-.7,.7): a.cyl('trim',(0,.82,z),(0,.9,z),.05,BLK,8); a.ball('light',.085,(0,.95,z),col='#ff8a14',sub=1)
    a.done(.6,.4)
    a=Asset('cone'); a.box('trim',(.46,.04,.46),(0,.02,0),BLK,.01); prof=[(.17,.04),(.13,.24),(.1301,.24),(.095,.42),(.0951,.42),(.045,.68)]
    for (r0,y0),(r1,y1),c in(((.17,.04),(.13,.26),'#d9551c'),((.13,.26),(.095,.44),'#e8e4da'),((.095,.44),(.04,.70),'#d9551c')): a.cyl('trim',(0,y0,0),(0,y1,0),r0,c,12,r1)
    a.done(.4,.3)
    a=Asset('bin'); a.cyl('trim',(0,0,0),(0,.92,0),.27,'#2f5a4a',12,.31); a.cyl('trim',(0,.92,0),(0,1.0,0),.33,GRY,12,.24); a.box('trim',(.3,.1,.04),(0,.78,.29),BLK); a.done(.5,.4)
    a=Asset('shelter') # bus shelter with lit panel, 4 m
    a.box('trim',(4.2,.12,1.7),(0,2.65,0),GRY,.04); a.box('light',(3.8,.03,.12),(0,2.57,.2),'#cfe6ff')
    for x in(-1.95,1.95): a.box('trim',(.1,2.6,.12),(x,1.3,-.7),BLK); a.box('trim',(.08,2.6,.08),(x,1.3,.6),BLK)
    a.box('trim',(2.4,.07,.45),(-.5,.5,-.4),'#7a5636',.02); both(lambda s:a.box('trim',(.08,.5,.35),(-.5+s*.95,.25,-.4),BLK)); a.box('trim',(1.1,1.9,.14),(1.3,1.3,-.68),BLK,.02); a.box('light',(.94,1.7,.01),(1.3,1.3,-.60),'#7a2ad0'); a.box('light',(.6,.5,.012),(1.3,1.6,-.595),'#1fc0d8'); a.box('light',(.7,.1,.012),(1.3,.9,-.595),'#ffd9f0')
    a.box('glass',(2.4,1.9,.04),(-.5,1.35,-.72)); a.done(.6,.7)
    a=Asset('cabinet'); a.box('trim',(1.0,1.35,.5),(0,.72,0),'#3f5148',.03); a.box('trim',(.02,1.2,.01),(0,.75,.255),BLK); a.box('trim',(.9,.1,.45),(0,.05,0),BLK); a.box('light',(.06,.06,.01),(.32,1.2,.256),'#ff8a14'); a.box('trim',(.22,.3,.01),(-.25,1.0,.256),'#d9c21c'); a.done(.5,.4)
    a=Asset('planter') # holo-lit bonsai planter
    a.plan('trim',[(0,[(.5,.5),(.6,.4),(.6,-.4),(.5,-.5)]),(.6,[(.6,.6),(.7,.5),(.7,-.5),(.6,-.6)]),(.62,[(.5,.5),(.6,.4),(.6,-.4),(.5,-.5)])],col='#3a3d44',bev=.02)
    a.tube('trim',[(0,.55,0),(.12,1.1,.05),(-.1,1.7,-.05),(.15,2.3,0)],[.12,.09,.07,.04],'#3b2a20',7)
    for p,r in(((-.35,1.95,.1),.5),((.4,2.2,-.1),.52),((.05,2.6,.05),.55),((.0,2.0,-.4),.38)): o=_ball(r,p,(1,.62,1),2); rough(o,.12,3,p[0]); a.add(o,'trim','#a8457a',80)
    a.box('light',(1.3,.03,.03),(0,.5,.60),'#d02a86'); a.box('light',(1.3,.03,.03),(0,.5,-.60),'#d02a86'); a.done(.7,.7)

# ------------------------------------------------------------------ landmarks
def landmarks():
    a=Asset('moxa') # noodle bar with a giant bowl on its roof; faces +z, 6 wide
    a.box('trim',(6,.25,3.6),(0,.12,0),'#4a4640',.03); a.box('trim',(5.8,2.9,.2),(0,1.6,-1.6),'#3a1a14'); both(lambda s:a.box('trim',(.2,2.9,2.4),(s*2.8,1.6,-.5),'#3a1a14'))
    a.box('trim',(5.4,1.05,.6),(0,.75,.62),'#7a2417',.03); a.box('trim',(5.6,.08,.85),(0,1.3,.66),'#a57c4c',.02)
    for k in range(14): a.box('trim',(.05,.85,.03),(-2.5+k*.385,.72,.93),'#4d150d')
    # tiled roof
    for k in range(9): a.box('trim',(6.7,.12,.42),(0,3.62-k*.095,-1.35+k*.38),'#20303a' if k%2 else '#2a3e4a',.02,(.25,0,0))
    a.box('light',(6.6,.06,.06),(0,2.80,1.86),'#ff3a86'); a.box('light',(5.0,.05,.1),(0,2.75,-.3),'#ffcf8a')
    for x in(-2.4,-1.2,0,1.2,2.4): a.ball('light',.24,(x,2.28,1.55),(1,1.25,1),'#ff4a18',2); a.cyl('trim',(x,2.55,1.55),(x,2.85,1.55),.015,BLK,4)
    for k in range(6): a.box('trim',(.62,.62,.03),(-1.7+k*.68,2.45,1.0),'#c8322a' if k%2 else '#a02820')
    for x in(-2,-1,0,1,2): a.cyl('trim',(x,.2,1.5),(x,.75,1.5),.05,MET,6); a.cyl('trim',(x,.75,1.5),(x,.84,1.5),.21,'#b03024',14)
    for x in(-1.8,-.9): a.cyl('trim',(x,1.0,-.8),(x,1.7,-.8),.34,'#8b929c',16)
    a.box('trim',(1.8,.9,.7),(1.2,.9,-1.0),'#8b929c',.03); a.box('light',(1.5,.5,.02),(1.2,2.1,-1.48),'#ffb35a'); a.box('light',(1.2,.5,.02),(-1.4,2.2,-1.48),'#d8405a')
    for x in(-1.6,-.4,.7,1.7): a.cyl('trim',(x,1.34,.7),(x,1.46,.7),.09,'#e9e4d8',12,.17); a.cyl('trim',(x,1.45,.7),(x,1.465,.7),.145,'#c98a3a',12)
    # cook
    a.ball('trim',.34,(.1,1.35,-.35),(1,1.3,.8),'#e6e0d2'); a.ball('trim',.17,(.1,1.98,-.3),col='#b98263'); a.cyl('trim',(.1,2.08,-.3),(.1,2.2,-.3),.17,'#d23a2a',12,.18)
    # bowl
    prof=[(.55,3.6),(.65,3.72),(1.15,4.0),(1.55,4.5),(1.7,5.0),(1.6,5.0),(1.45,4.55)]
    a.tube('trim',[(0,y+i*1e-5,-.2) for i,(r,y) in enumerate(prof)],[r for r,y in prof],'#c8322a',28); a.ring('light',(0,4.62,-.2),1.63,.035,'y','#ffb021',30,4); a.cyl('trim',(0,4.80,-.2),(0,4.86,-.2),1.56,'#c98a3a',26)
    for k in range(9): t=k*.7; a.tube('trim',[(math.cos(t)*1.1,4.84,-.2+math.sin(t)*1.1),(math.cos(t+.5)*.6,5.12,-.2+math.sin(t+.5)*.6),(math.cos(t+2.4)*1.0,4.86,-.2+math.sin(t+2.4)*1.0)],.07,'#ecd28a',6)
    a.ball('trim',.36,(.6,4.95,.45),(1,.55,1),'#f3ecdc'); a.ball('light',.17,(.6,5.08,.48),(1,.7,1),'#ff9a1e',2); a.box('trim',(.8,.9,.04),(-.7,5.2,-.7),'#16241c',rot=(-.3,.3,.1)); a.box('trim',(.8,.9,.04),(-.35,5.3,-.85),'#16241c',rot=(-.3,.1,-.1))
    both(lambda s:a.tube('trim',[(.5+s*.14,4.9,-.5),(1.9+s*.2,6.7,-1.1)],[.05,.075],'#8a3a22',7)); a.done(.7,1.0)
    a=Asset('depotkit') # canopy, dock and clutter in front of the depot door; faces +z, 14 wide
    for x in(-6.6,6.6): a.box('trim',(.5,5.0,.5),(x,2.5,.6),'#d9791c',.04); a.box('trim',(.9,.8,.9),(x,.4,.6),'#6b675f',.05); [a.box('trim',(.52,.22,.52),(x,1.2+k*.7,.6),BLK) for k in range(5)]
    a.box('trim',(14.4,.5,1.5),(0,5.1,.3),GRY,.05); a.box('light',(13.6,.06,.06),(0,4.86,1.02),'#ffb35a'); a.box('light',(13.6,.08,.05),(0,5.2,1.07),'#1ab4d8')
    for k in range(7): a.box('trim',(9.6,.06,.08),(0,.6+k*.6,.12),'#123a48')
    for i,(x,y,z,s,c) in enumerate(((5.0,.45,1.3,.9,'#23303a'),(5.0,1.3,1.3,.75,'#5a3a1c'),(4.1,.4,1.5,.75,'#3a4450'),(-5.2,.5,1.2,1.0,'#5a3a1c'),(-4.3,.35,1.5,.7,'#23303a'))):
        a.box('trim',(s,s*.9,s),(x,y,z),c,.03,(0,i*.4,0)); a.box('light',(s*.5,.05,.01),(x,y+s*.1,z+s*.52),'#1ab4d8') if i%2==0 else None
    a.box('trim',(1.1,.7,1.5),(-5.4,.6,3.0),'#d9b01c',.06); a.box('trim',(1.0,.06,1.0),(-5.4,2.0,2.8),BLK,.02); [a.cyl('trim',(-5.4+x,.9,2.8+z),(-5.4+x,2.0,2.8+z),.03,BLK,5) for x in(-.45,.45) for z in(-.45,.45)]
    a.box('trim',(.9,2.2,.08),(-5.4,1.2,3.86),MET); both(lambda s:(a.box('trim',(.12,.05,1.1),(-5.4+s*.28,.16,4.4),MET),a.cyl('trim',(-5.4+s*.5,.25,2.5),(-5.4+s*.62,.25,2.5),.25,RUB,12),a.cyl('trim',(-5.4+s*.5,.25,3.5),(-5.4+s*.62,.25,3.5),.25,RUB,12)))
    a.box('light',(.2,.1,.1),(-5.4,2.1,2.8),'#ff8a14'); a.done(.6,1.0)
    a=Asset('spirekit') # crown of buttresses around the base, radius about 25, plus halo collars
    for k in range(8):
        t=2*math.pi*k/8; c,s=math.cos(t),math.sin(t); P=lambda r,y:(c*r,y,s*r)
        a.tube('trim',[P(24.6,2.8),P(24.2,20),P(22.6,42),P(19.4,66)],[1.5,1.2,.8,.25],'#1c2029',5); a.tube('light',[P(26.0,3.2),P(25.2,20),P(23.3,42),P(19.7,66)],[.14,.12,.10,.05],'#1ab4d8',4)
    for y,R in((24,24.5),(110,17.6),(170,13.8),(212,11.2)): a.ring('trim',(0,y,0),R,.7,'y','#1c2029',40,5); a.ring('light',(0,y-.8,0),R+.3,.12,'y','#d02a86',40,4)
    a.done(0)
    a=Asset('plazakit') # emitter pedestal plus ring benches; collider radius 3.4
    a.plan('trim',[(0,[(3.0,1.4),(3.3,0.0),(3.0,-1.4),(1.4,-3.0),(0,-3.3)]),(.01,[(3.0,1.4),(3.3,0.0),(3.0,-1.4),(1.4,-3.0),(0,-3.3)])],col=GRY) if False else None
    for r,y0,y1,c in((3.3,0,.35,'#2b2f36'),(2.7,.35,.8,'#1c2029'),(1.6,.8,1.5,'#2b2f36')): a.cyl('trim',(0,y0,0),(0,y1,0),r,c,24); a.ring('light',(0,y1,0),r-.06,.035,'y','#1ab4d8',32,4)
    for k in range(6):
        t=2*math.pi*k/6; c,s=math.cos(t),math.sin(t); a.tube('trim',[(c*2.2,.8,s*2.2),(c*2.5,2.2,s*2.5),(c*1.7,3.6,s*1.7),(c*.9,4.2,s*.9)],[.26,.2,.14,.05],MET,6); a.tube('light',[(c*2.4,1.0,s*2.4),(c*2.68,2.2,s*2.68),(c*1.85,3.65,s*1.85)],.03,'#d02a86',4)
    a.ball('light',.55,(0,2.2,0),col='#1ab4d8',sub=2); a.done(.5,1.0)
    a=Asset('substation') # transformer yard, 5 x 3 x 3 (box collider footprint unchanged: none)
    a.box('trim',(5,.3,3),(0,.15,0),'#5f5c55',.03); a.box('trim',(2.1,2.3,1.9),(1.2,1.45,0),'#39424a',.05)
    for k in range(8): both(lambda s:a.box('trim',(.06,1.8,.28),(.35+k*.245,1.4,s*1.06),'#59636c',.01))
    for x in(.6,1.2,1.8):
        for k in range(4): a.cyl('trim',(x,2.6+k*.16,0),(x,2.7+k*.16,0),.17,'#7a4a34',10)
        a.cyl('trim',(x,2.6,0),(x,3.35,0),.07,'#7a4a34',8); a.tube('trim',[(x,3.35,0),(x-1.2,3.9,.1),(-2.0,4.6,0)],.03,BLK,5)
    a.box('trim',(1.0,1.9,.9),(-.9,1.25,.7),'#3f5148',.03); a.box('trim',(.4,.5,.02),(-.9,1.6,1.16),BLK); a.box('trim',(.5,.44,.02),(1.2,1.6,.965),'#d9c21c'); a.done(.6,.8)

def frame(name):
    vs=[o.matrix_world@v.co for o in bpy.data.objects if o.name.startswith(name+'__') for v in o.data.vertices]
    lo=Vector([min(v[i] for v in vs) for i in range(3)]); hi=Vector([max(v[i] for v in vs) for i in range(3)]); return (lo+hi)/2,(hi-lo).length
def shots(names,ang=(35,)):
    if not PREV: return
    for n in names:
        for o in bpy.data.objects: o.hide_render=not o.name.startswith(n+'__')
        c,d=frame(n)
        for g in ang: preview(f'{PREV}/{n}_{g}.png',d*1.5,d*.45,c,g,520)
    for o in bpy.data.objects: o.hide_render=False
for f,fn,names,ang in(('truck.glb',truck,['truck','wheel','crate'],(35,150)),('vehicles.glb',lambda:(cars(),rivals(),air()),[f'car{i}' for i in range(4)]+[f'rival{i}' for i in range(3)]+['fly0','fly1','drone'],(35,)),('city.glb',lambda:(props(),landmarks()),['stall','vend0','lamp','shelter','planter','barrier','moxa','depotkit','substation','plazakit','ac'],(30,))):
    if os.environ.get('ONLY') and os.environ['ONLY'] not in f: continue
    reset(); fn(); export(os.path.join(OUT,f),anim=False); shots(names,ang)
