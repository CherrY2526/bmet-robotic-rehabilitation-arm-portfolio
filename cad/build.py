"""Parametric tabletop rehabilitation motion demonstrator (all dimensions mm).

Reference servo: Adafruit #1404 / D125F, mounting pattern 48.3 x 10.
Shaft offset & mounting-face to horn height are nominal fit assumptions.
Measure the purchased units and revise OFFSET and HORN_RISE before fabrication.
"""
from pathlib import Path
import csv, math, json
import cadquery as cq
from cadquery import exporters

ROOT = Path(__file__).resolve().parent
PARTS = ROOT / "parts"
PARTS.mkdir(exist_ok=True)
MEDIA = ROOT.parent / "media"
MEDIA.mkdir(exist_ok=True)
DENSITY = 1.27e-3  # grams/mm^3; conservative fully dense PETG estimate
OFFSET = 9.8
HORN_RISE = 12.0
SERVO_L, SERVO_W = 39.3, 19.4
SERVO_WINDOW = (40.5, 20.6)
SERVO_HOLE_PITCH = (48.3, 10.0)
L1, L2 = 85.0, 65.0
SHOULDER_Z = 48.0
DECK_TOP = 41.0
ROTOR_Z = DECK_TOP + HORN_RISE
ROTOR_TOP = ROTOR_Z + 5
AXIS_Z = ROTOR_TOP + SHOULDER_Z
YOKE_FACE = 28.0
UPPER_IN = YOKE_FACE + HORN_RISE  # 40
FOREARM_OUT = UPPER_IN - HORN_RISE  # 28
FOREARM_IN = FOREARM_OUT - 5.0  # 23
RING_HEIGHT = HORN_RISE - 0.5  # 0.5mm nominal PTFE wear strips
M3, M4, M8 = 3.4, 4.5, 8.4
BEARING_D = 22.3
parts = {}

def box(x, y, z, xy=(0,0), z0=0):
    return cq.Workplane("XY").box(x,y,z,centered=(True,True,False)).translate((*xy,z0))

def disc(d,h,xy=(0,0),z=0):
    return cq.Workplane("XY").center(*xy).circle(d/2).extrude(h).translate((0,0,z))

def cut_holes(p, points, d, depth=200, z=-60):
    for x,y in points:
        p=p.cut(disc(d,depth,(x,y),z))
    return p

def slot(x,y,length,width,angle=0,z=-1,h=30):
    return (cq.Workplane("XY").center(x,y).slot2D(length,width,angle).extrude(h)
            .translate((0,0,z)))

def fit_window(p, cx=0, cy=0, z=0, depth=40):
    p=p.cut(box(*SERVO_WINDOW,depth,(cx+OFFSET,cy),z-1))
    for dx in (-SERVO_HOLE_PITCH[0]/2, SERVO_HOLE_PITCH[0]/2):
        for dy in (-5,5):
            p=p.cut(slot(cx+OFFSET+dx,cy+dy,7.0,3.6,0,z-1,depth))
    return p

def horn_pattern(p,cx=0,cy=0,z=0,depth=40):
    p=p.cut(disc(7.5,depth,(cx,cy),z-1))
    for angle in (0,90,180,270):
        a=math.radians(angle)
        p=p.cut(slot(cx+11.5*math.cos(a),cy+11.5*math.sin(a),7.0,2.9,angle,z-1,depth))
    return p

def bearing_pattern(p,cx=0,cy=0,z=0,depth=40):
    p=p.cut(disc(BEARING_D,depth,(cx,cy),z-1))
    return cut_holes(p,[(cx-14.7,cy),(cx+14.7,cy)],M3,depth,z-1)

def capsule(xa,xb,width,h):
    return box(xb-xa,width,h,((xa+xb)/2,0)).union(disc(width,h,(xa,0))).union(disc(width,h,(xb,0)))

def tube(od,id,length):
    return cq.Workplane("XY").circle(od/2).circle(id/2).extrude(length)

def add(key,p):
    shape=p.val()
    if not shape.isValid() or len(shape.Solids())!=1 or shape.Volume()<=0:
        raise RuntimeError(f"Invalid/disconnected solid {key}")
    parts[key]=shape
    return shape

# Base support; deck has large 4 mm through holes for clamped spacer stack.
base_pts=[(x,y) for x in (-63,63) for y in (-52,52)]
bottom=cut_holes(box(150,130,6),base_pts,M4)
# Two extra clamp/screw mounting slots; base must be anchored externally.
for x in (-58,58): bottom=bottom.cut(slot(x,0,12,5.3,90))
add("P01_base_plate",bottom)
deck=cut_holes(box(150,130,5),base_pts,M4)
deck=fit_window(deck)
ring_pts=[(50*math.cos(math.radians(a)),50*math.sin(math.radians(a))) for a in (45,135,225,315)]
deck=cut_holes(deck,ring_pts,M3)
# Cable opening on deck, inside ring, away from rotating central horn.
deck=deck.cut(slot(-37,0,13,7,90))
add("P02_servo_deck",deck)
add("P03_base_standoff",tube(12,M4,30))
ring=cq.Workplane("XY").circle(56).circle(43).extrude(RING_HEIGHT)
ring=cut_holes(ring,ring_pts,M3)
# Counterbores recess screw heads beneath the glide surface.
for pt in ring_pts: ring=ring.cut(disc(6.6,3.5,pt,RING_HEIGHT-3.5))
add("P04_yaw_support_ring",ring)
rotor=disc(116,5)
rotor=horn_pattern(rotor)
yoke_pts=[(x,y) for x in (-24,24) for y in (-20,20)]
rotor=cut_holes(rotor,yoke_pts,M4)
# Cable route slots; allow slack and strain relief at a stationary edge.
rotor=rotor.cut(slot(-37,0,12,7,90))
add("P05_yaw_rotor",rotor)

# Yoke: base spans x=-35..45 and both plates; side faces +/-28mm.
# Plate sketches lie in XY with Y corresponding to the arm's Z direction.
floor=cut_holes(box(80,64,5,(5,0)),yoke_pts,M4)
drive=box(74,66,5,(9,-10))  # local axis at (0,0); extends z=5..71 after transform
drive=fit_window(drive)
idler=box(48,66,7.5,(0,-10))
idler=bearing_pattern(idler)
def wall(shape,y_outer):
    return shape.rotate((0,0,0),(1,0,0),90).translate((0,y_outer,SHOULDER_Z))
# drive plate outer face -28 (extrudes -Y), so local z=0 face at -23; cut
# pattern through plate; servo mounting plane is y=-28 outer face.
yoke=floor.union(wall(drive,-23)).union(wall(idler,28))
# Gusset foot webs on the inner sides, well away from servo body envelope.
# Small blocks at the bottom join both uprights robustly to base.
for xx in (-18,22):
    for yy in (-22,21):
        yoke=yoke.union(box(8,8,9,(xx,yy),z0=2))
add("P06_shoulder_yoke",yoke)

# Upper fork. Two long rails; drive side carries elbow servo on its inner face.
# Cut slots at shoulder for stock horn, and mount window at elbow.
upperdrive=capsule(0,L1,28,5).union(box(65,33,5,(L1+9,0)))
upperdrive=horn_pattern(upperdrive)
upperdrive=fit_window(upperdrive,L1)
upperdrive=cut_holes(upperdrive,[(43,-7),(43,7)],M3)
upperdrive=upperdrive.union(disc(36,5,(0,0))) # boss; recut holes after union
upperdrive=horn_pattern(upperdrive)
add("P07_upper_drive_rail",upperdrive)

upperidler=capsule(0,L1,24,7.5).union(disc(36,7.5,(0,0))).union(disc(42,7.5,(L1,0)))
upperidler=cut_holes(upperidler,[(0,0)],M8)
upperidler=bearing_pattern(upperidler,L1)
upperidler=cut_holes(upperidler,[(43,-7),(43,7)],M3)
add("P08_upper_idler_rail",upperidler)
add("P09_upper_tie_spacer",tube(9,M3,2*UPPER_IN))
add("P10_pivot_spacer",tube(11.5,M8,HORN_RISE))

# Forearm fork: two light rails and a marker bridge. No gripper/payload.
foredrive=capsule(0,L2,19,5).union(disc(36,5,(0,0))).union(disc(24,5,(L2,0)))
foredrive=horn_pattern(foredrive)
foredrive=cut_holes(foredrive,[(34,0),(L2,0)],M3)
add("P11_forearm_drive_rail",foredrive)
foreidler=capsule(0,L2,19,5).union(disc(28,5,(0,0))).union(disc(24,5,(L2,0)))
foreidler=cut_holes(foreidler,[(0,0)],M8)
foreidler=cut_holes(foreidler,[(34,0),(L2,0)],M3)
add("P12_forearm_idler_rail",foreidler)
add("P13_forearm_tie_spacer",tube(9,M3,2*FOREARM_IN))
# Print tip cross piece with axis along Z; rotate to transverse in assembly.
marker=box(18,10,2*FOREARM_IN)
marker=marker.cut(disc(M3,2*FOREARM_IN+2,z=-1))
add("P14_tip_marker",marker)
# One inexpensive fit coupon checks all interfaces before printing the arm.
coupon=box(145,42,5,(50,0))
coupon=fit_window(coupon)
coupon=bearing_pattern(coupon,65,0)
coupon=horn_pattern(coupon,101,0)
add("P15_interface_fit_coupon",coupon)

# Purchased parts are neutral envelopes for checking placement, not supplier CAD.
# Servo mounting flange underside at local Z=0; shaft centered x=y=0,
# horn mounting face at z=HORN_RISE; assumed rear protrusion is 26.7.
def servo_envelope():
    body=box(SERVO_L,SERVO_W,34,(OFFSET,0),-26.7)
    ears=box(55.3,SERVO_W,2.5,(OFFSET,0),0)
    head=disc(13,4,(0,0),7.3)
    shaft=disc(6,5,(0,0),7.0)
    return body.union(ears).union(head).union(shaft).val()

def horn_envelope():
    # Simplified supplied horn; not a printed spline!
    h=disc(29,2.8,z=HORN_RISE-2.8)
    return horn_pattern(h,z=HORN_RISE-2.8).val()

def bearing_envelope():
    return tube(22,8,7).val()

def transform(shape,axis,angle,delta):
    return shape.rotate((0,0,0),axis,angle).translate(delta)

def rail(shape, face_y, flip=False):
    # Plate local XY -> world XZ; extruded dimension goes +/- world Y.
    # flip=False local +Z -> -Y (plate extends left)
    # flip=True: mirror across local XY before rotation via a reflection.
    if flip: shape=shape.mirror("XY")
    return transform(shape,(1,0,0),90,(0,face_y,0))

def transverse(shape, y0):
    # local +Z -> +Y, translate to desired start
    return transform(shape,(1,0,0),-90,(0,y0,0))

def assembly(yaw=0, shoulder=75, elbow=40):
    """List (name, world shape, RGB, group). Absolute upper pitch; elbow flexion."""
    items=[]
    def entry(name,shape,col,grp): items.append((name,shape,col,grp))
    slate=(0.23,0.30,0.35); teal=(0.08,0.48,0.52); green=(0.22,0.66,0.64)
    gold=(0.97,0.65,0.23); metal=(0.66,0.70,0.72); black=(0.13,0.15,0.18)
    def at(key,x=0,y=0,z=0): return parts[key].translate((x,y,z))
    def turn(s): return s.rotate((0,0,0),(0,0,1),yaw)
    def upper(s):
        return turn(s.rotate((0,0,0),(0,1,0),-shoulder).translate((0,0,AXIS_Z)))
    def fore(s):
        ang=shoulder-elbow
        return turn(s.rotate((0,0,0),(0,1,0),-ang).translate(
            (L1*math.cos(math.radians(shoulder)),0,AXIS_Z+L1*math.sin(math.radians(shoulder)))))
    entry("P01 Base",at("P01_base_plate"),slate,"fixed")
    for i,(x,y) in enumerate(base_pts):
        entry(f"P03 Standoff {i+1}",at("P03_base_standoff",x,y,6),slate,"fixed")
    entry("P02 Deck",at("P02_servo_deck",z=36),slate,"fixed")
    entry("P04 Glide ring",at("P04_yaw_support_ring",z=DECK_TOP),slate,"fixed")
    entry("S1 Yaw servo (reference)",servo_envelope().translate((0,0,DECK_TOP)),black,"hardware")
    entry("H1 Yaw horn (reference)",turn(horn_envelope().translate((0,0,DECK_TOP))),metal,"hardware")
    entry("P05 Rotor",turn(at("P05_yaw_rotor",z=ROTOR_Z)),teal,"yaw")
    entry("P06 Shoulder yoke",turn(at("P06_shoulder_yoke",z=ROTOR_TOP)),teal,"yaw")
    # Servo sits on outside drive wall, body projects inward (positive Y).
    shservo=transform(servo_envelope(),(1,0,0),90,(0,-YOKE_FACE,AXIS_Z))
    entry("S2 Shoulder servo (reference)",turn(shservo),black,"hardware")
    entry("H2 Shoulder horn (reference)",upper(transform(horn_envelope(),(1,0,0),90,(0,-YOKE_FACE,0))),metal,"hardware")
    entry("B1 Shoulder bearing",turn(transverse(bearing_envelope(),20.75).translate((0,0,AXIS_Z))),metal,"hardware")
    entry("P10 Shoulder pivot spacer",upper(transverse(parts["P10_pivot_spacer"],YOKE_FACE)),metal,"upper")
    entry("P07 Upper drive rail",upper(rail(parts["P07_upper_drive_rail"],-UPPER_IN)),green,"upper")
    entry("P08 Upper idler rail",upper(rail(parts["P08_upper_idler_rail"],UPPER_IN,True)),green,"upper")
    for z in (-7,7):
        tie=transverse(parts["P09_upper_tie_spacer"],-UPPER_IN).translate((43,0,z))
        entry(f"P09 Upper tie {z}",upper(tie),slate,"upper")
    # Elbow servo flange seats at inner face of left upper rail; shaft faces +Y.
    elservo=transform(servo_envelope(),(1,0,0),-90,(L1,-UPPER_IN,0))
    # Flipping the servo around X keeps the shaft x-offset and reverses its depth.
    entry("S3 Elbow servo (reference)",upper(elservo),black,"hardware")
    entry("B2 Elbow bearing",upper(transverse(bearing_envelope(),UPPER_IN+0.25).translate((L1,0,0))),metal,"hardware")
    entry("H3 Elbow horn (reference)",fore(transform(horn_envelope(),(1,0,0),-90,(0,-UPPER_IN,0))),metal,"hardware")
    entry("P10 Elbow pivot spacer",fore(transverse(parts["P10_pivot_spacer"],FOREARM_OUT)),metal,"fore")
    entry("P11 Forearm drive rail",fore(rail(parts["P11_forearm_drive_rail"],-FOREARM_OUT,True)),green,"fore")
    entry("P12 Forearm idler rail",fore(rail(parts["P12_forearm_idler_rail"],FOREARM_OUT)),green,"fore")
    entry("P13 Forearm tie",fore(transverse(parts["P13_forearm_tie_spacer"],-FOREARM_IN).translate((34,0,0))),slate,"fore")
    entry("P14 Marker bridge",fore(transverse(parts["P14_tip_marker"],-FOREARM_IN).translate((L2,0,0))),gold,"fore")
    return items

def save():
    # Export the printable single bodies in local build coordinates.
    rows=[]
    quantities={"P03_base_standoff":4,"P09_upper_tie_spacer":2,"P10_pivot_spacer":2}
    for key,s in parts.items():
        exporters.export(s,str(PARTS/(key+".step")))
        exporters.export(s,str(PARTS/(key+".stl")),tolerance=0.15,angularTolerance=0.25)
        b=s.BoundingBox()
        rows.append([key,quantities.get(key,1),
                     round(b.xlen,2),round(b.ylen,2),round(b.zlen,2),
                     round(s.Volume(),2),round(s.Volume()*DENSITY,2)])
    with (ROOT/"part_dimensions.csv").open("w",newline="") as f:
        w=csv.writer(f);w.writerow(["part","quantity","bbox_x_mm","bbox_y_mm","bbox_z_mm","volume_mm3","solid_PETG_mass_g_each"]);w.writerows(rows)
    a=cq.Assembly(name="BMET rehabilitation motion demonstrator")
    for name,s,color,_ in assembly(): a.add(s,name=name,color=cq.Color(*color))
    a.save(str(ROOT/"assembly_home.step"))

if __name__=="__main__":
    save()
    print(f"Exported {len(parts)} valid single-solid parts and a home-pose assembly.")
