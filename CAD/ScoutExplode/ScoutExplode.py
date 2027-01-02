import adsk.core as c, adsk.fusion as f
import math,json,traceback
GROUP='ScoutExplode13'
def screws(elbows,wrists):
    # Seat, head-out unit normal, motion group, exploded translation (mm)
    for s in (-1,1):
        for t in (-1,1):
            yield 'Lid',3,12,(s*25.7,t*13,31.4),(0,0,1),False,(0,0,69)
            yield 'Face',3,25,(s*18.55,23,t*17.3+138.5),(0,1,0),True,(0,127,158)
        yield 'Base clamp',3,16,(s*8.2,0,26.215),(0,0,-1),False,(0,0,-47)
        yield 'Head clamp',3,20,(s*10.8,0,117),(0,0,1),True,(0,0,153)
        yield 'Retainer',2,8,(s*15,12,83),(0,1,0),True,(0,94,94)
        for label,L,x,y,z,dx,dz in [('Shoulder',25,41,0,138.5,101,158),('Elbow',25,51,*elbows[s],111,139),('Wrist',16,51,*wrists[s],111,115)]:
            yield label,3,L,(s*x,y,z),(s,0,0),True,(s*dx,0,dz)
        for y in (-25.6,0):
            yield 'Idler',3,25,(s*47.1,y,13),(s,0,0),False,(s*79,0,0)
    yield 'Pitch pivot',3,8,(-21,0,68),(-1,0,0),False,(-74,0,74)
    for z in (62,74):
        yield 'Horn',2,6,(20.5,0,z),(1,0,0),False,(75,0,74)

def pitch(y,z,a):
    return y*math.cos(a)-(z-68)*math.sin(a),68+y*math.sin(a)+(z-68)*math.cos(a)
def make_solid(m,d,L):
    def p(x,y,z):return c.Point3D.create(x/10,y/10,z/10)
    def cyl(z,r,end,r2):
        return m.createCylinderOrCone(p(0,0,z),r/10,p(0,0,end),r2/10)
    h,R,af,deep=(1.65,2.85,2,.95) if d==3 else (2,1.9,1.5,1)
    shaft=cyl(-L,d/2,.15,d/2)
    def op(a,b,mode):
        if not m.booleanOperation(a,b,mode):raise RuntimeError('Fastener solid operation failed')
    u=f.BooleanTypes.UnionBooleanType
    op(shaft,cyl(0,R,h*.42,R) if d==3 else cyl(0,R,h,R),u)
    if d==3:op(shaft,cyl(h*.42-.05,R+.02,h,1.72),u)
    # Intersection of three strips creates a hexagonal key socket.
    for i in range(3):
        a=i*math.pi/3
        t=m.createBox(c.OrientedBoundingBox3D.create(p(0,0,h-deep/2+.1),c.Vector3D.create(math.cos(a),math.sin(a),0),c.Vector3D.create(-math.sin(a),math.cos(a),0),af/10,.6,(deep+.2)/10))
        if i==0:key=t
        else:op(key,t,f.BooleanTypes.IntersectionBooleanType)
    op(shaft,key,f.BooleanTypes.DifferenceBooleanType)
    return shaft

def field(obj,key):
    a=obj.attributes.itemByName(GROUP,key)
    return a.value if a else None
def install(root):
    a=math.radians(float(root.attributes.itemByName('Scout','Pitch').value))
    existing={field(o,'bolt') for o in root.occurrences}
    elbows={};wrists={}
    for o in root.occurrences:
        n=o.component.name
        if n.startswith(('REF Left M3x8 screw','REF L M3 shoulder screw shank','REF R M3 shoulder screw shank')):o.isLightBulbOn=False
        if ' Wrist bearing' in n or ' Upper bearing 94' in n:
            bb=o.boundingBox
            y,z=pitch((bb.minPoint.y+bb.maxPoint.y)*5,(bb.minPoint.z+bb.maxPoint.z)*5,-a)
            (wrists if 'Wrist' in n else elbows)[-1 if n.startswith('L ') else 1]=(y,z)
    if len(elbows)!=2 or len(wrists)!=2:raise ValueError('Use a complete ScoutRoute Rev 12, 13 or 14 assembly.')
    m=f.TemporaryBRepManager.get()
    built={}
    for j,(label,d,L,pos,axis,moving,delta) in enumerate(screws(elbows,wrists),1):
        tag='%02d'%j
        if tag in existing:continue
        if (d,L) not in built:built[d,L]=make_solid(m,d,L)
        x,y,z=pos
        if moving:y,z=pitch(y,z,a)
        normal=c.Vector3D.create(*axis)
        right=c.Vector3D.create(0,1,0) if axis[0] else c.Vector3D.create(1,0,0)
        mat=c.Matrix3D.create()
        mat.setWithCoordinateSystem(c.Point3D.create(x/10,y/10,z/10),right,normal.crossProduct(right),normal)
        o=root.occurrences.addNewComponent(mat)
        try:
            name='S'+tag+' M%d x %d '%(d,L)+label
            o.component.name=name
            o.component.bRepBodies.add(m.copy(built[d,L])).name=name
            if moving:o.attributes.add('Scout','Moving','yes')
            o.attributes.add(GROUP,'offset',json.dumps(delta))
            o.attributes.add(GROUP,'bolt',tag)
        except:
            o.deleteMe()
            raise

def displacement(o):
    v=field(o,'offset')
    if v:return json.loads(v)
    n=o.component.name
    if n.startswith('REF '):n=n[4:]
    side=-1 if n.startswith('L ') else 1
    for key,x,y,z in [
        ('01A ',0,0,0),('01B ',0,0,43),('01C ',0,0,-20),('01D ',0,0,7),
        ('rail floor',0,0,0),('rail lid',0,0,43),('LM2596',0,-40,14),
        ('Battery',0,0,22),('DIANN DRV',0,34,20),('DIANN upright',0,20,2),
        ('nominal body',19,22,7),('Shaft envelope',19,22,7),
        ('TPU window',98,0,-28),('10T',42,0,0),('Idler bearing',56,0,0),('Idler collar',18,0,0),
        ('02 Lower',0,0,74),('02D',-36,0,74),('Fixed horn',37,0,74),('spindle',20,0,74),
        ('02B',0,0,94),('02C',0,65,94),('Pitch servo',0,33,94),
        ('03A',0,0,124),('HeadWire',0,76,158),('FaceWire',0,-62,158),('EyeBowl',0,-102,158),
        ('03B',0,-41,158),('Front6',0,-5,158),('Rear8',0,51,158),('03E',0,11,158),
        ('3923',0,31,158),('Camera board',0,-23,158),('Lens',0,-78,158),
        ('wire',0,-62,184),('Status LED',0,-62,203),('03D',0,-62,183),
        ('Inside wedge',10,0,158),('Angled shoulder',15,0,158),('Thrust washer',30,0,158),
        ('Upper arm',43,0,158),('Upper bearing',57,0,158),('Slotted forearm',70,0,139),
        ('Wrist bearing',85,0,115),('Curved hand',70,0,115)]:
        if key in n:return (side*x,y,z)
    return None

def positions(root,amount):
    items=[];mats=[]
    for o in root.occurrences:
        saved=field(o,'home')
        if amount==0 and not saved:continue
        delta=displacement(o)
        if not saved and (not delta or not any(delta)):continue
        if not saved:
            saved=json.dumps(list(o.transform2.asArray()))
            o.attributes.add(GROUP,'home',saved)
        a=json.loads(saved)
        if amount and delta:
            for i in range(3):a[i*4+3]+=delta[i]*amount/10
        mat=c.Matrix3D.create()
        if not mat.setWithArray(a):raise RuntimeError('Invalid transform')
        items.append(o);mats.append(mat)
    if items:
        root.attributes.add(GROUP,'open','yes')
        if not root.transformOccurrences(items,mats,True):raise RuntimeError('Could not reposition parts. Run Restore.')
    if not amount:
        for o in items:o.attributes.itemByName(GROUP,'home').deleteMe()
        flag=root.attributes.itemByName(GROUP,'open')
        if flag:flag.deleteMe()

def run(context):
    app=c.Application.get()
    ui=app.userInterface
    try:
        design=f.Design.cast(app.activeProduct)
        if not design or not design.rootComponent.attributes.itemByName('Scout','Pitch'):
            ui.messageBox('Open the ScoutRoute Rev 12, 13 or 14 robot first.');return
        root=design.rootComponent
        opened=field(root,'open')
        value,cancel=ui.inputBox('Enter screws for assembled hardware, explode for the full view, a percentage from 1 to 150, or restore.','Scout | Assembly views','restore' if opened else 'explode')
        if cancel:return
        value=value.strip().lower()
        amount={'restore':0,'screws':0,'explode':1}.get(value)
        if amount is None:amount=float(value.rstrip('%'))/100
        if not 0<=amount<=1.5:raise ValueError('Choose 0 through 150 percent.')
        if not opened and value!='restore':install(root)
        positions(root,amount)
        app.activeViewport.fit()
        app.activeViewport.refresh()
    except Exception:
        ui.messageBox(traceback.format_exc())
