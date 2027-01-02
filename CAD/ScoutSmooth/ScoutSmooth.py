import adsk.core as c
import adsk.fusion as f
import math,time,traceback,adsk

def run(context):
    app=c.Application.get()
    ui=app.userInterface
    try:
        design=f.Design.cast(app.activeProduct)
        if not design:
            ui.messageBox('Open the ScoutRoute assembly first.')
            return
        root=design.rootComponent
        if root.attributes.itemByName('ScoutExplode13','open'):
            ui.messageBox('Run ScoutExplode and enter restore before bending.');return
        attr=root.attributes.itemByName('Scout','Pitch')
        if not attr:
            ui.messageBox('Run ScoutRoute first, then run ScoutSmooth in that design.')
            return
        start=float(attr.value)
        items=[(oc,oc.transform2.asArray()) for oc in root.occurrences if oc.attributes.itemByName('Scout','Moving')]
        if not items:raise ValueError('No marked upper parts.')
        value,cancel=ui.inputBox('Enter play for a sweep, or a fixed angle from -10 to 30 degrees. Positive looks down.','Scout spine','play')
        if cancel:return
        parts=[oc for oc,_ in items]
        matrices=[c.Matrix3D.create() for _ in parts]
        def pose(deg):
            rad=math.radians(deg-start)
            co,si=math.cos(rad),math.sin(rad)
            for (_,old),mat in zip(items,matrices):
                arr=list(old)
                for j in range(4):
                    h=6.8 if j==3 else 0
                    y,z=old[4+j],old[8+j]-h
                    arr[4+j]=co*y-si*z
                    arr[8+j]=h+si*y+co*z
                if not mat.setWithArray(arr):raise RuntimeError('Invalid transform')
            if not root.transformOccurrences(parts,matrices,True):
                raise RuntimeError('Fusion could not position the upper assembly.')
            app.activeViewport.refresh()
        restore=True
        try:
            if value.strip().lower()=='play':
                last=start
                for target in (30,-10,start):
                    duration=abs(target-last)/12.0
                    if duration==0:continue
                    begin=time.perf_counter()
                    while True:
                        now=time.perf_counter()
                        u=min(1.0,(now-begin)/duration)
                        pose(last+(target-last)*(.5-.5*math.cos(math.pi*u)))
                        adsk.doEvents()
                        if u>=1:break
                        delay=1/60-(time.perf_counter()-now)
                        if delay>0:time.sleep(delay)
                    last=target
            else:
                target=float(value)
                if not -10<=target<=30:raise ValueError('Choose -10 through 30 degrees.')
                pose(target)
                root.attributes.add('Scout','Pitch',str(target))
                restore=False
        finally:
            if restore:pose(start)
    except Exception:
        ui.messageBox(traceback.format_exc())
