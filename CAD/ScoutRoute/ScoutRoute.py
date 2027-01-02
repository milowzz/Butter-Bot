import json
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

import adsk.core as c
import adsk.fusion as f
import traceback, math

# Millimetres. Front is -Y. Change these inputs and rerun in a fresh document.
LEFT_LIFT = 0  # degrees forward, 0 to 90
RIGHT_LIFT = 0
HEIGHT = 180
PITCH_DEG = 0  # positive looks down, range -10 to 30
PIN = 68
CAMERA_CLEARANCE = 16
PIVOT = 3.4
SERVO_GAP = 1.0  # mm per face around nominal case
NUT_AF = 5.8  # 5.5 mm nut, 0.30 total clearance
AXLE = 5.4  # free-running idlers
DRIVE_BORE = 2.95  # 3 mm round shaft, trial interference
SHOW_HARDWARE = True

def run(context):
    app = c.Application.get()
    try:
        app.documents.add(c.DocumentTypes.FusionDesignDocumentType)
        design = f.Design.cast(app.activeProduct)
        design.designType = f.DesignTypes.DirectDesignType
        root = design.rootComponent
        root.attributes.add('Scout','Pitch',str(PITCH_DEG))
        m = f.TemporaryBRepManager.get()
        def p(x,y,z):
            return c.Point3D.create(x/10,y/10,z/10)
        def b(x,y,z,w,d,h):
            return m.createBox(c.OrientedBoundingBox3D.create(p(x,y,z),
                c.Vector3D.create(1,0,0),c.Vector3D.create(0,1,0),w/10,d/10,h/10))
        def rod(x,y,z,axis,length,dia):
            v = [length/2 if i==axis else 0 for i in range(3)]
            a,h,k = v
            return m.createCylinderOrCone(p(x-a,y-h,z-k),dia/20,p(x+a,y+h,z+k),dia/20)
        def op(body,tools,kind):
            for tool in tools:
                if not m.booleanOperation(body,tool,kind):
                    raise RuntimeError('Solid operation failed')
            return body
        def join(body,*tools):
            return op(body,tools,f.BooleanTypes.UnionBooleanType)
        def cut(body,*tools):
            return op(body,tools,f.BooleanTypes.DifferenceBooleanType)
        moving = False
        assert -10 <= PITCH_DEG <= 30
        def part(name,body):
            if moving and PITCH_DEG:
                pose=c.Matrix3D.create()
                pose.setToRotation(math.radians(PITCH_DEG),c.Vector3D.create(1,0,0),p(0,0,PIN))
                if not m.transform(body,pose):
                    raise RuntimeError(name)
            occ = root.occurrences.addNewComponent(c.Matrix3D.create())
            if moving: occ.attributes.add('Scout','Moving','yes')
            comp = occ.component
            comp.name = name
            comp.bRepBodies.add(body).name = name
        def ref(name,body):
            if SHOW_HARDWARE:
                part('REF '+name,body)
        # Both shells use the assembled origin. Front points toward -Y.
        import os
        for filename,label in [('N20Tray.stl','01A Rounded lower tray'),('Base2.stl','01B Socket lid')]:
            occ=root.occurrences.addNewComponent(c.Matrix3D.create())
            if moving: occ.attributes.add('Scout','Moving','yes')
            occ.component.name=label
            occ.component.meshBodies.add(os.path.join(os.path.dirname(__file__),filename),
                f.MeshUnits.MillimeterMeshUnit)
        def nut_slot(body,x,y,h,reach):
            # Rear loading rectangular anti-rotation pocket
            cut(body,b(x,y+(reach-3.4)/2,h,NUT_AF,reach+3.4,2.7))
        for sx in (-1,1):
            for sy in (-1,1):
                tx,ty=25.7*sx,13*sy
                tab=b(tx,ty,18.1,8.4,9,22.2)
                cut(tab,rod(tx,ty,24,2,14,3.4))
                nut_slot(tab,tx,ty,22.6,6)
                part('01D Bonded lid tab '+str(sx)+' '+str(sy),tab)
        # 21.35 x 8.35 tongue enters the existing 21.6 x 8.6 socket.
        lid=b(0,0,32.9,21.35,8.35,5.6)
        H = HEIGHT-75
        # Symmetric taper with a constant front-to-back depth.
        def tapered(z0,z1,w0,w1,depth):
            blank=b(0,0,(z0+z1)/2,w1+2,depth,z1-z0)
            for side in (-1,1):
                edge=side*w0/2
                tool=b(edge+side*15,0,z0,30,depth+8,100)
                mat=c.Matrix3D.create()
                mat.setToRotation(side*math.atan2(w1-w0,2*(z1-z0)),
                                  c.Vector3D.create(0,1,0),p(edge,0,z0))
                if not m.transform(tool,mat):
                    raise RuntimeError('Taper cutter')
                cut(blank,tool)
            return blank
        # Stationary lower yoke. Servo body moves with the chest.
        post=tapered(35.4,47,17.5,21,17)
        # Flared transition, then constant inner gap and sloped outer cheeks.
        join(post,tapered(42,53,19.4,38,18))
        cheeks=tapered(52.95,68,37.99,41,18)
        join(post,cheeks)
        cut(post,b(0,0,62,33,22,18))
        for xx in (-18.5,18.5):
            join(post,rod(xx,0,PIN,0,4,18))
        for xx in (-18.5,18.5):
            cut(post,rod(xx,0,PIN,0,8,2.6 if xx<0 else 6))
        for zz in (62,74):
            cut(post,rod(18,0,zz,0,6,2.2))
        join(lid,post)
        # Raised nut seats outside cable path, above socket.
        join(lid,b(0,0,40,26,17,8.6))
        # Clamp the socket from below with an independent removable plate.
        shoe=b(0,0,27.715,30,16,3)
        cut(shoe,b(0,0,27.715,9.2,6.4,6))
        for x in (-8.2,8.2):
            cut(lid,rod(x,0,36.5,2,14,3.4))
            nut_slot(lid,x,0,39,10)
            cut(shoe,rod(x,0,27.715,2,5,3.4))
        part('01C Under-lid clamp - M3x16',shoe)
        cut(lid,b(0,0,36,8.6,6,18),b(0,6,42,8.6,14,7))
        def rear_guide(body,z):
            guide=b(0,14.75,z,14,13.5,3)
            cut(guide,b(0,16,z,10,7,6))
            join(body,guide)
        rear_guide(lid,49)
        part('02 Lower post and fixed yoke',lid)
        part('02D Pitch sleeve',cut(rod(-14.85,0,PIN,0,3.3,5),rod(-14.85,0,PIN,0,5,3.25)))
        horn=rod(15.5,0,PIN,0,2,16)
        for zz in (62,74):
            cut(horn,rod(15.5,0,zz,0,4,1.7))
        ref('Fixed horn on right cheek',horn)
        ref('Servo output spindle',rod(13.25,0,PIN,0,2.5,5))
        moving=True
        angle=math.radians(PITCH_DEG)
        chest=tapered(78,H,32,46,20)
        join(chest,tapered(59,79,28.6,32.18,20))
        cut(chest,rod(17.1,0,PIN,0,5.8,16.8))
        # Open rear pocket, Gap per side, with a removable rear pad.
        g = SERVO_GAP
        cut(chest,b(0,4-g,73.5,24+2*g,20,23+2*g),
            rod(-14,0,PIN,0,5,5.4),rod(14,0,PIN,0,6,8),
            b(14,6,PIN,6,12,8))
        cut(chest,b(0,1.5,98,10,9,19),b(0,7,94,10,14,7.5))
        rear_guide(chest,88)
        for x in (-10.8,10.8):
            cut(chest,rod(x,0,101,2,11,3.4))
            nut_slot(chest,x,0,100,12)
        # Clamp lands on both sides of the opening in the sloping head floor.
        saddle=b(0,1.5,114.5,38,9,5)
        plane=b(0,0,103.68,55,42,20)
        mat=c.Matrix3D.create()
        mat.setToRotation(-math.atan(.1922),c.Vector3D.create(1,0,0),p(0,0,113.68))
        if not m.transform(plane,mat):
            raise RuntimeError('Saddle bevel')
        cut(saddle,plane,b(0,0,114,10.4,8.6,10))
        for xx in (-10.8,10.8):
            cut(saddle,rod(xx,0,114,2,10,3.4))
        for side in (-1,1):
            cut(saddle,b(18.5*side,1.5,117,7,12,1))
        part('03A Inside head clamp - M3x20',saddle)
        strap=join(b(0,11,83,34,2,6),b(0,8.1+g/2,83,23.6,4.2-g,4))
        for x in (-15,15):
            cut(chest,rod(x,7,83,1,10,1.7))
            cut(strap,rod(x,11,83,1,5,2.2))
        part('02B Tapered direct drive chest',chest)
        part('02C Rear servo retainer',strap)
        ref('Pitch servo 24 x 12 x 23',b(0,0,73.5,24,12,23))
        import os
        def shell(filename,cx,cy,dy):
            mat=c.Matrix3D.create()
            co,si=math.cos(angle),math.sin(angle)
            dz=138.5+cy-PIN
            mat.setWithCoordinateSystem(p(-cx,co*dy-si*dz,PIN+si*dy+co*dz),
                c.Vector3D.create(1,0,0),c.Vector3D.create(0,si,-co),c.Vector3D.create(0,co,si))
            occ=root.occurrences.addNewComponent(mat)
            if moving: occ.attributes.add('Scout','Moving','yes')
            occ.component.name=filename
            occ.component.meshBodies.add(os.path.join(os.path.dirname(__file__),filename),
                f.MeshUnits.MillimeterMeshUnit)
        shell('HeadWire.stl',-5.50153,-5.27083,-17)
        shell('FaceWire.stl',-16.58445,-32.47706,-28.52136135)
        shell('EyeBowl.stl',-16.58445,-32.47706,-28.52136135)
        if SHOW_HARDWARE:
            co,si=math.cos(angle),math.sin(angle)
            for xx,label in [(-23,'Yellow'),(-14.5,'Red')]:
                loopPose=c.Matrix3D.create()
                loopPose.setWithCoordinateSystem(p(xx,PIN*si,PIN*(1-co)),
                    c.Vector3D.create(1,0,0),c.Vector3D.create(0,co,si),c.Vector3D.create(0,-si,co))
                loopOcc=root.occurrences.addNewComponent(loopPose)
                if moving: loopOcc.attributes.add('Scout','Moving','yes')
                loopOcc.component.name='REF '+label+' wire'
                loopOcc.component.meshBodies.add(os.path.join(os.path.dirname(__file__),'WireLoop.stl'),
                    f.MeshUnits.MillimeterMeshUnit)
            ref('Status LED',rod(22.259,-25.75,172,2,7,5))
        # Paired slide channels, bonded on the inside of the face.
        for sign,label in [(-1,'lower'),(1,'upper')]:
            rail=b(0,-21.2,138.5+sign*15.125,22,11.4,2)
            join(rail,b(0,-26.2625,138.5+sign*13.3,22,1.275,2.6),
                 b(0,-16.4375,138.5+sign*13.3,22,1.875,2.6))
            part('03B Camera slide '+label,rail)
        # Rev 14. Tray open toward rear. Drilling guide supplied separately.
        tray=b(0,12,138.5,42.8,2,40.4)
        for x,z,width,height in [(0, -11.25, 34.5, 2), (0, 11.25, 34.5, 2), (-16.25, 0, 2, 20.5), (16.25, -7.125, 2, 6.25), (16.25, 7.125, 2, 6.25)]:
            join(tray,b(x,15.6,138.5+z,width,5.6,height))
        for xx in (-18.55,18.55):
            for zz in (121.2,155.8):
                cut(tray,b(xx,12,zz,3.4,4,3.4))
                front=rod(xx,8,zz,1,6,6)
                rear=join(rod(xx,15,zz,1,4,6),rod(xx,18.9,zz,1,4.2,4.3))
                for label,body in [('Front6',front),('Rear8',rear)]:
                    cut(body,rod(xx,13,zz,1,20,3.4))
                    part('03C '+label+' '+str(xx)+' '+str(zz),body)
        part('03E Speaker tray',tray)
        ref('3923 envelope only',b(0,16,138.5,30,5,20))
        ref('Camera board',b(0,-21.5,138.5,34,8,28))
        ref('Lens',rod(0,-29.5,138.5,1,8,14))
        adapter=join(rod(22.259,-25.75,165.821,2,1,7.5),rod(22.259,-25.75,168.771,2,5.1,6.375))
        cut(adapter,rod(22.259,-25.75,168.321,2,8,5.2))
        part('03D LED adapter',adapter)
        moving=False
        # Opposed rails. Nominal 0.17 bond layer on each shell.
        pcb_t=1.6
        slot=pcb_t+0.30
        mid=-21.6
        for sign,label in [(1,'floor'),(-1,'lid')]:
            z0=17.2-sign*11.85
            rail=b(0,mid,z0+sign*.6,46.5,slot+2.4,1.2)
            for side in [-1,1]:
                join(rail,b(side*22.5,mid,z0+sign*1.8,1.5,slot+2.4,1.6))
                for face in [-1,1]:
                    join(rail,b(side*8,mid+face*(slot/2+.6),z0+sign*1.8,6,1.2,1.6))
            part('01E LM2596 rail '+label,rail)
        ref('LM2596 PCB assumed',b(0,mid,17.2,43.2,pcb_t,21))
        ref('LM2596 component allowance only',b(0,(-33.25+mid-pcb_t/2)/2,17.2,43.2,33.25+mid-pcb_t/2,17.8))
        ref('LM2596 solder allowance only',b(0,(mid+pcb_t/2-19.25)/2,17.2,43.2,-19.25-mid-pcb_t/2,17.8))
        ref('Battery Gens Ace 2S max body - no leads',b(0,-7.6,14,42,22,12))
        seat=b(0,9.5,6.3,10,11,1.6)
        join(seat,b(0,8.075,9.2,10,2,4.6),b(0,12.9625,7.4,10,4.075,1))
        part('DIANN upright holder',seat)
        ref('DIANN DRV8833 PCB',b(0,10,15.1,18.5,1.6,16))
        moving=True
        for s,side in [(-1,'L'),(1,'R')]:
            moving=True
            def tube(label,x,y,z,length,dia=5):
                t=rod(x,y,z,0,length,dia)
                cut(t,rod(x,y,z,0,length+2,3.25))
                return t
            def link(x,top,bottom):
                a = b(x,0,(top+bottom)/2,6,11,top-bottom)
                for z in (top,bottom):
                    a = join(a,rod(x,0,z,0,6,11))
                    a = cut(a,rod(x,0,z,0,9,5.4))
                return a
            # Taper-matched shoulder seat. Head wall runs from 33.5 to 22.5.
            boss=rod(s*29.5,0,138.5,0,9,15)
            tool=b(s*(28.12222-10),0,138.5,20,24,24)
            mat=c.Matrix3D.create()
            mat.setToRotation(math.atan(s*11/45),c.Vector3D.create(0,0,1),p(s*28.12222,0,138.5))
            if not m.transform(tool,mat):
                raise RuntimeError('Shoulder plane')
            cut(boss,tool,rod(s*29,0,138.5,0,12,PIVOT))
            part(side+' Angled shoulder seat',boss)
            # Inside wedge presents a flat locknut seat.
            wedge=rod(s*24.5,0,138.5,0,6,10)
            flat=24.84296
            tool=b(s*(flat+10),0,138.5,20,22,22)
            mat=c.Matrix3D.create()
            mat.setToRotation(math.atan(s*.19224837),c.Vector3D.create(0,0,1),p(s*flat,0,138.5))
            if not m.transform(tool,mat):
                raise RuntimeError('Inside plane')
            cut(wedge,tool,rod(s*24,0,138.5,0,10,PIVOT))
            part(side+' Inside wedge',wedge)
            for pos in (34.2,40.8):
                ring=rod(s*pos,0,138.5,0,.4,7)
                cut(ring,rod(s*pos,0,138.5,0,2,3.2))
                ref(side+' Thrust washer '+str(pos),ring)
            lift=LEFT_LIFT if s<0 else RIGHT_LIFT
            assert 0 <= lift <= 90
            phi=-math.radians(lift)
            def raised(body):
                if lift:
                    rot=c.Matrix3D.create()
                    rot.setToRotation(phi,c.Vector3D.create(1,0,0),p(0,0,138.5))
                    if not m.transform(body,rot):
                        raise RuntimeError('Shoulder pose')
                return body
            for zz in (138.5,94):
                part(side+' Upper bearing '+str(zz),raised(tube('',s*37.5,0,zz,6.2)))
            part(side+' Wrist bearing',raised(tube('',s*46,-32*math.sin(math.pi/10),94-32*math.cos(math.pi/10),5.2)))
            part(side+' Upper arm',raised(link(s*37.5,138.5,94)))
            fx=s*46
            fore=join(b(fx,0,78,10,11,32),rod(fx,0,94,0,10,11),rod(fx,0,62,0,10,11))
            cut(fore,rod(fx,0,94,0,12,PIVOT),rod(fx,0,62,0,12,PIVOT),
                b(fx,0,62,5.4,14,14))
            bend=math.radians(18)
            mat=c.Matrix3D.create()
            mat.setToRotation(-bend,c.Vector3D.create(1,0,0),p(fx,0,94))
            if not m.transform(fore,mat):
                raise RuntimeError('Elbow pose')
            part(side+' Slotted forearm',raised(fore))
            import json
            with open(os.path.join(os.path.dirname(__file__),'hand.json')) as fp:
                profile=json.load(fp)
            occ=root.occurrences.addNewComponent(c.Matrix3D.create())
            if moving: occ.attributes.add('Scout','Moving','yes')
            comp=occ.component
            comp.name=side+' Curved hand'
            sk=comp.sketches.add(comp.xYConstructionPlane)
            sk.isComputeDeferred=True
            lines=sk.sketchCurves.sketchLines
            pts=[p(u,v,0) for u,v in profile]
            first=lines.addByTwoPoints(pts[0],pts[1])
            last=first
            for pt in pts[2:]:
                last=lines.addByTwoPoints(last.endSketchPoint,pt)
            lines.addByTwoPoints(last.endSketchPoint,first.startSketchPoint)
            sk.isComputeDeferred=False
            ext=comp.features.extrudeFeatures.addSimple(sk.profiles.item(0),
                c.ValueInput.createByReal(.5),f.FeatureOperations.NewBodyFeatureOperation)
            raw=ext.bodies.item(0)
            hand=cut(m.copy(raw),rod(0,0,2.5,2,8,5.4))
            raw.deleteMe()
            sk.isLightBulbOn=False
            comp.bRepBodies.add(hand)
            mat=c.Matrix3D.create()
            co,si=math.cos(angle),math.sin(angle)
            dz=94-32*math.cos(bend)-138.5
            wy=-32*math.sin(bend)
            ca,sa=math.cos(angle+phi),math.sin(angle+phi)
            mat.setWithCoordinateSystem(p(fx-2.5,ca*wy-sa*dz-si*(138.5-PIN),PIN+sa*wy+ca*dz+co*(138.5-PIN)),
                c.Vector3D.create(0,ca,sa),c.Vector3D.create(0,-sa,ca),c.Vector3D.create(1,0,0))
            occ.transform2=mat
            moving=False
            ref(side+' GA12-N20 nominal body',rod(s*16,25.6,13,0,26,12))
            ref(side+' Shaft envelope',rod(s*34,25.6,13,0,10,3))
            x = s*40.5
            import json, os
            with open(os.path.join(os.path.dirname(__file__),'outline.json')) as file:
                outline=json.load(file)
            # Original XY profile mapped onto YZ. Local z=4 points outboard.
            for y,label in [(-25.6,'Front'),(0,'Center'),(25.6,'Drive')]:
                occ=root.occurrences.addNewComponent(c.Matrix3D.create())
                if moving: occ.attributes.add('Scout','Moving','yes')
                comp=occ.component
                comp.name=side+' '+label+' 10T'
                sk=comp.sketches.add(comp.xYConstructionPlane)
                sk.isComputeDeferred=True
                lines=sk.sketchCurves.sketchLines
                pts=[p(u,v,0) for u,v in outline]
                first=lines.addByTwoPoints(pts[0],pts[1])
                last=first
                for pt in pts[2:]:
                    last=lines.addByTwoPoints(last.endSketchPoint,pt)
                lines.addByTwoPoints(last.endSketchPoint,first.startSketchPoint)
                sk.isComputeDeferred=False
                ext=comp.features.extrudeFeatures.addSimple(sk.profiles.item(0),
                    c.ValueInput.createByReal(.4),f.FeatureOperations.NewBodyFeatureOperation)
                raw=ext.bodies.item(0)
                wheel=m.copy(raw)
                join(wheel,rod(0,0,1.5,2,13,12))
                cut(wheel,rod(0,0,1.5,2,16,DRIVE_BORE if label=="Drive" else AXLE))
                raw.deleteMe()
                sk.isLightBulbOn=False
                comp.bRepBodies.add(wheel)
                mat=c.Matrix3D.create()
                mat.setWithCoordinateSystem(p(x-2*s,y,13),c.Vector3D.create(0,0,1),
                    c.Vector3D.create(0,-s,0),c.Vector3D.create(s,0,0))
                occ.transform2=mat
            for yy in (-25.6,0):
                part(side+' Idler bearing '+str(yy),tube('',s*40,yy,13,13.4))
                part(side+' Idler collar '+str(yy),tube('',s*32.65,yy,13,1.3,7))
            R=32/math.pi
            def capsule(r,w):
                return join(b(x,0,13,w,51.2,2*r),*[rod(x,y,13,0,w,2*r) for y in (-25.6,25.6)])
            belt=cut(capsule(R+1,14),capsule(R-1,16))
            stations=[]
            for i in range(8):
                stations.extend([(-25.6+6.4*i,0),(25.6-6.4*i,math.pi)])
            for i in range(5):
                stations.extend([(25.6,i*math.pi/5),(-25.6,math.pi+i*math.pi/5)])
            for y,a in stations:
                def pad(dx,r,w,d,h):
                    body=b(x+dx,y,13+r,w,d,h)
                    if a:
                        mat=c.Matrix3D.create()
                        mat.setToRotation(-a,c.Vector3D.create(1,0,0),p(x,y,13))
                        if not m.transform(body,mat):
                            raise RuntimeError('Rotation failed')
                    return body
                cut(belt,pad(0,R,4.4,3.15,5))
                for dx in (-4.8,4.8):
                    join(belt,pad(dx,12,3.8,4,2))
            part(side+' TPU window track',belt)
# inserted in ScoutRoute.run after geometry creation
        import re
        colors={}
        missing=set()
        specs={'PLA+':['pla+','plaplus'],'PETG':['petg','polyethyleneterephthalateglycol'],'TPU 95A':['tpu95a','thermoplasticpolyurethane95a']}
        stock={}
        def key(s):
            return re.sub('[^a-z0-9+]','',s.lower())
        for lib in app.materialLibraries:
            try:
                for mat in lib.materials:
                    n=key(mat.name)
                    for spec,names in specs.items():
                        if n in names and spec not in stock:
                            stock[spec]=mat
            except Exception:
                continue
        install(root)
        def finish(n):
            if re.match(r"^S[0-9]{2} M",n):return "", "697984"
            if n.startswith('REF '):
                for tag,rgb in [('Yellow','F5C400'),('Red','C8102E'),('LED','C8102E'),('Lens','163949'),('PCB','265C45'),('board','265C45'),('servo','244F87'),('Battery','333840')]:
                    if tag in n:return '',rgb
                return '','737A81'
            if 'EyeBowl' in n:return 'PLA+','202124'
            if 'HeadWire' in n or 'FaceWire' in n:return 'PLA+','C5C7CA'
            if 'TPU window' in n:return 'TPU 95A','171717'
            if n.startswith('01'):return 'PETG','BFC2C6'
            if n.startswith('02B') or n.startswith('02C'):return 'PETG','85898E'
            if '10T' in n:return 'PETG','303236'
            if n.startswith(('L ','R ')):return 'PETG','45494E'
            return 'PETG','34373C'
        for oc in root.occurrences:
            cp=oc.component
            spec,rgb=finish(cp.name)
            if spec:
                cp.attributes.add('Scout','Filament',spec)
                cp.description='Print material: '+spec
            if rgb not in colors:
                look=design.appearances.add('Scout '+rgb)
                look.color=c.Color.create(*bytes.fromhex(rgb),255)
                look.roughness=.82 if rgb!='163949' else .18
                colors[rgb]=look
            for group in (cp.bRepBodies,cp.meshBodies):
                for body in group:
                    if spec:
                        try:
                            body.material=stock[spec]
                            if key(body.material.name) not in specs[spec]:missing.add(spec)
                        except Exception:
                            missing.add(spec)
                    try:
                        if hasattr(body,'isSuppressFaceGroupColors'):
                            body.isSuppressFaceGroupColors=True
                        body.appearance=colors[rgb]
                    except Exception:
                        oc.appearance=colors[rgb]
        app.activeViewport.fit()
        if missing:
            app.userInterface.messageBox('Colors applied. Physical grade unavailable or not applied on some bodies: '+', '.join(sorted(missing))+'. See component descriptions for print targets. Do not rely on mass values.')

    except Exception:
        app.userInterface.messageBox(traceback.format_exc())


















