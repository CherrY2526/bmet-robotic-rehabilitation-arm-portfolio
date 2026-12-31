"""Render the standalone engineering design and verification report."""
from pathlib import Path
from reportlab.pdfgen import canvas
from reportlab.lib.colors import HexColor, white
from reportlab.lib.pagesizes import letter
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import Paragraph, Table, TableStyle
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.utils import ImageReader
from PIL import Image
import csv, math, tempfile
TEMP=tempfile.TemporaryDirectory()
D=Path(__file__).resolve().parent; M=D.parent/'media'
P=D/'Robotic_Rehabilitation_Arm_Engineering_Report.pdf'
for key,fn in [('Sans','LiberationSans-Regular.ttf'),('Bold','LiberationSans-Bold.ttf'),('Serif','LiberationSerif-Regular.ttf')]:
    pdfmetrics.registerFont(TTFont(key,'/usr/share/fonts/truetype/liberation/'+fn))
INK=HexColor('#153243');TEAL=HexColor('#126E75');MUTED=HexColor('#446575');PALE=HexColor('#E8F1F2');LINE=HexColor('#CBD9DB');RED=HexColor('#9B3832')
c=canvas.Canvas(str(P),pagesize=letter,pageCompression=1)
c.setTitle('Robotic Rehabilitation Arm | Engineering Design Report');c.setAuthor('Yashmith Gunti | AI-assisted portfolio design')
PAGE=12
class Layout:
    def __init__(self,n,title,subtitle):
        self.n=n;self.y=682
        c.setFillColor(TEAL);c.rect(0,779,612,13,fill=1,stroke=0)
        c.setFillColor(TEAL);c.setFont('Bold',9.5);c.drawString(45,751,'BMET ROBOTICS PORTFOLIO / ENGINEERING DESIGN REPORT')
        c.setFont('Bold',24);c.setFillColor(INK);c.drawString(45,716,title)
        c.setFont('Sans',10.8);c.setFillColor(MUTED);c.drawString(45,695,subtitle)
        self.y=675
    def gap(self,n=8):self.y-=n
    def h(self,s):
        if self.y<85:raise ValueError(f'page {self.n}: heading overflow')
        c.setFillColor(TEAL);c.setFont('Bold',13);c.drawString(45,self.y-1,s);self.y-=19
    def p(self,s,size=11.2,leading=15.4,color=INK,font='Sans',after=8):
        p=Paragraph(s,ParagraphStyle('t',fontName=font,fontSize=size,leading=leading,textColor=color))
        _,h=p.wrap(522,1000);p.drawOn(c,45,self.y-h);self.y-=h+after
    def call(self,s):
        p=Paragraph(s,ParagraphStyle('call',fontName='Bold',fontSize=10.5,leading=14.5,textColor=INK))
        _,h=p.wrap(498,1000)
        c.setFillColor(PALE);c.roundRect(45,self.y-h-18,522,h+18,7,fill=1,stroke=0);p.drawOn(c,57,self.y-h-9);self.y-=h+28
    def table(self,headers,rows,widths,size=9.5,leading=12.2):
        def pp(x,head=False):
            return Paragraph(str(x),ParagraphStyle('cell',fontName='Bold' if head else 'Sans',fontSize=size,leading=leading,textColor=white if head else INK))
        data=[[pp(x,True) for x in headers]]+[[pp(x) for x in row] for row in rows]
        t=Table(data,colWidths=widths,hAlign='LEFT')
        t.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,0),TEAL),('VALIGN',(0,0),(-1,-1),'TOP'),
            ('ROWBACKGROUNDS',(0,1),(-1,-1),[white,PALE]),('LINEBELOW',(0,0),(-1,0),.5,TEAL),
            ('LEFTPADDING',(0,0),(-1,-1),7),('RIGHTPADDING',(0,0),(-1,-1),7),
            ('TOPPADDING',(0,0),(-1,-1),5),('BOTTOMPADDING',(0,0),(-1,-1),5)]))
        _,h=t.wrap(522,1000);t.drawOn(c,45,self.y-h);self.y-=h+10
    def img(self,name,maxh,caption=None):
        f=M/name
        im=Image.open(f);w,h=im.size;scale=min(522/w,maxh/h);w*=scale;h*=scale
        jpg=Path(TEMP.name)/(f.stem+".jpg")
        im=im.convert("RGB")
        im.thumbnail((1150,1150),Image.Resampling.LANCZOS)
        im.save(jpg,quality=82,optimize=True)
        c.drawImage(str(jpg),45+(522-w)/2,self.y-h,w,h);self.y-=h+5
        if caption:self.p(caption,9.1,12.2,MUTED,after=7)
    def end(self):
        assert self.y>=56,f'page {self.n} bottom overflow {self.y}'
        c.setStrokeColor(LINE);c.line(45,45,567,45)
        c.setFont('Sans',8.8);c.setFillColor(MUTED);c.drawString(45,31,'Yashmith Gunti  |  Educational prototype  |  Rev 1.0  |  30 Dec 2026')
        c.drawRightString(567,31,f'{self.n} / {PAGE}');c.showPage()

# 1
l=Layout(1,'Robotic Rehabilitation Arm','DESKTOP MOVEMENT DEMONSTRATOR  /  mechanical + electrical + embedded software')
l.img('assembly_home.jpg',390)
l.call('Engineering deliverable: complete digital CAD assembly, 15 printable designs, Arduino firmware, wiring, bill of materials, calibration process and verification evidence.')
l.p('<b>Prepared for:</b> Yashmith Gunti | Biomedical engineering / BMET portfolio')
l.p('<b>Design status:</b> CAD and host-software verification completed. Physical fabrication, Arduino AVR compilation, motor commissioning and clinical validation have not been performed.',10.5,14.1,after=0)
l.end()

# 2
l=Layout(2,'01 | Project definition','Purpose, requirements and design decisions')
l.h('Problem and biomedical relevance')
l.p('Rehabilitation robotics combines human-joint-inspired geometry, instrumentation, embedded software and repeatable motion. This project demonstrates these concepts on a tabletop using a self-contained, unloaded mechanism. The controlled shoulder and elbow angles are engineering coordinates, not patient treatment targets.')
l.h('Functional requirements')
l.table(['ID','Design requirement','Verification approach'],[
('R1','Three controlled position axes: yaw, shoulder and elbow.','CAD pose and software limits.'),
('R2','Use affordable Arduino Uno and three positional feedback servos.','Pin map, wiring and firmware.'),
('R3','Parametric 3D-printable mechanical structure using standard bearings and stock servo horns.','15 STEP/STL exports and physical fit coupon.'),
('R4','Measure shaft position and log commanded / estimated angle.','ADC calibration and serial data.'),
('R5','Constrain motion; require explicit arm and latch stop/tracking faults.','Host state-machine tests; bench check pending.'),
('R6','No payload, wearable use or human contact.','Bench-only operating scope; physical guarding pending.')],[42,278,202])
l.h('Design choice')
l.p('A three-axis arm was selected rather than a gripper-equipped or wearable device: it concentrates on position tracking and joint kinematics, reduces actuator count, and avoids intentional human contact. The marker makes motion visible without serving as a handhold or load attachment.')
l.call('This is not an exoskeleton, validated medical robot, therapy device or safety-rated controller. Use only for a secured, supervised engineering demonstration.')
l.end()

# 3
l=Layout(3,'02 | Kinematics and envelope','Three generalized coordinates, nominal link geometry and limits')
l.img('kinematics.png',292)
l.table(['Axis','Coordinate','Command limits','Home'],[
('J1','Base yaw about vertical Z','-35 to +35 degrees','0 degrees'),
('J2','Shoulder absolute pitch from horizontal','55 to 95 degrees','75 degrees'),
('J3','Elbow flexion relative to upper link','15 to 65 degrees','40 degrees')],[54,218,160,90],size=10)
l.h('Forward kinematics')
l.p('With upper length L1 = 85 mm, forearm length L2 = 65 mm, shoulder center height H = 106 mm, and joint angles y (yaw), s (shoulder) and e (elbow), radial reach r = L1 cos(s) + L2 cos(s - e). The end marker coordinates are x = r cos(y), y-position = r sin(y), z = H + L1 sin(s) + L2 sin(s - e).')
l.p('Home marker is approximately (75.2, 0.0, 225.4) mm. Firmware uses this angle convention; actual horn alignment and direction must be measured before enabling. The 3D CAD checks discrete poses only.',10.7,14.4)
l.end()

# 4
l=Layout(4,'03 | Mechanical design','Custom printed parts with purchased servo and bearing interfaces')
l.img('part_gallery.jpg',383)
l.p('14 unique part types assemble into the mechanism; P15 is the print-first interface coupon. The downloadable archive includes each solid in STEP and STL, the colored assembly STEP, and dimensional/mass CSV. Source uses named CadQuery parameters, enabling geometry revisions after real component measurements.',10.8,14.7)
l.call('Fit before printing: measure the actual servo flange and horn, bearing bore and hardware. The 9.8 mm shaft offset and 12 mm horn rise are planning assumptions, not confirmed part specifications.')
l.end()

# 5
l=Layout(5,'04 | Part and interface details','Nominal dimensions in mm; quantity excludes purchased hardware')
rows=[
('P01','Base plate','1','150 x 130 x 6; four standoff holes and bench slots'),
('P02','Servo deck','1','150 x 130 x 5; slotted servo mount'),
('P03','Base spacer','4','30 length; M4 through hole'),
('P04','Yaw support ring','1','112 OD; 86 ID; 11.5 height + measured shim'),
('P05','Yaw rotor','1','116 OD x 5; horn slots and yoke fasteners'),
('P06','Shoulder yoke','1','48 center height; one servo and one 608 seat'),
('P07/P08','Upper fork rails','1 each','85 pivot spacing; servo / bearing distal ends'),
('P09','Upper tie tube','2','80 long; M3 rod'),
('P10','Idler spacers','2','12 nominal length; adjust for actual horn rise'),
('P11/P12','Forearm rails','1 each','65 center-to-marker; stock horn / M8 pivot'),
('P13','Forearm tie tube','1','46 long; M3 rod'),
('P14','Tip marker','1','18 x 10 x 46; high-visibility bridge'),
('P15','Fit-test coupon','1','Servo mount, bearing hole and horn pattern')]
l.table(['Part','Name','Qty','Key dimensions / feature'],rows,[62,120,52,288],size=9.5,leading=11.5)
l.h('Critical interfaces and DFM')
l.p('D125F: case 39.3 x 19.4 x 38.7; tab pitch 48.3 x 10 [1]. Mount window 40.5 x 20.6 and 7.0 x 3.6 adjustable slots. Use the included stock horn rather than a printed spline; four radial clearance slots (7.0 x 2.9, nominal radius 11.5) must suit actual horn holes. 608 bearing: 8 bore, 22 OD, 7 wide [4]; modeled bore 22.3. Use outer-race retainers and smooth-grip M8 idler pivots.')
l.p('Print P15 first. Initial PETG slicer setup: 0.2 mm layers, four perimeters and 35-50% infill; plates flat, yoke supported where needed. No FEA, strength, manufacturing tolerance or durability validation has been performed.',10.4,14)
l.end()

# 6
l=Layout(6,'05 | Mechanical assembly','Build in stages, then commission with a secured base and no load')
l.img('exploded_assembly.jpg',318)
l.table(['Stage','Assembly sequence'],[
('1 / Base','P01 + four P03 + P02 on M4 through bolts. Secure the base to a bench. Mount yaw servo downward through deck window.'),
('2 / Yaw','P04 with recessed screws and PTFE track shim. Mount stock horn to P05; adjust contact to support rotor without bind.'),
('3 / Shoulder','P06 to P05; drive servo points outward. Install idler bearing and retain only its outer race.'),
('4 / Upper','P07 stock horn; P08 M8 idler/sleeve. P09 ties separate and align the rails.'),
('5 / Elbow & tip','Elbow motor facing inward at P07 distal end; P08 bearing supports P12. Add P11, P12, P13 tie and P14 marker.')],[95,427],size=9.4,leading=12)
l.p('Real screws, washers, locknuts, support shim and cables are omitted from CAD. Check their clearance at assembly, add service loops and guarding, and use a nonhuman-contact catch/support before de-energizing. See BUILD_GUIDE.md.',10.2,13.5)
l.end()

# 7
l=Layout(7,'06 | Engineering analysis','Static gravity estimates and load assumptions — not a motor rating')
l.h('Actuator selection')
l.p('Three identical D125F/Adafruit #1404 standard-size feedback servos reduce geometry and wiring complexity. Vendor data: 48.8 g each, 3.8 kgf-cm reported torque at 4.8 V and 5.0 kgf-cm at 6 V [1]. 3.8 kgf-cm converts to approximately 0.373 N·m. This is a stall/reference-level value, not a continuous or safe operating torque.')
l.h('Gravity moment calculation')
l.p('The CAD analysis uses fully dense PETG at an assumed 1.27 g/cm³, geometry-derived moving-part mass and centroid, 48.8 g elbow servo, 12 g bearing, 4 g horn and 20 g + 15 g hardware allowances. For each link mass, static gravitational moment is approximately mass × 9.81 m/s² × the horizontal distance from the relevant axis. Sum signed contributions and take absolute values. No added payload is assumed.')
l.table(['Quantity','Computed / published value','Interpretation'],[
('Shoulder peak','0.108 N·m','Sampled 5-degree shoulder/elbow grid.'),
('Elbow peak','0.024 N·m','Same grid; no added payload.'),
('Reported torque, 4.8 V','0.373 N·m','Vendor figure converted; not continuous rating.'),
('Static shoulder/reference','29%','Planning comparison only; not safety factor.')],[160,126,236])
l.h('Limitations')
l.p('The model omits dynamic/inertial loads, friction, cable drag, gearbox losses, stress, backlash, servo heating, and real part variation. The yaw ring is a shimmed glide support, not a certified bearing system. No claim of load capacity is made. Verify real joint masses and moving current on a restrained unloaded bench prototype; reduce weight or redesign if any servo struggles.')
l.call('Do not use stall figures to specify payload or to intentionally stall a servo. No clinical or human-limb loading is permitted.')
l.end()

# 8
l=Layout(8,'07 | Electrical design','External regulated servo rail, independent logic power and position signals')
l.img('wiring.png',352)
l.h('Power and feedback design')
l.p('Uno receives USB logic power. Three positional servos use separate nominal 5 V DC power via a rated disconnect and protected distribution. Common ground is required; external +5 V never connects to Uno +5 V. Verify motor-rail current and wiring ratings under one-servo then three-servo unloaded conditions. The chosen 5 A adapter is provisional because worst-case current has not been measured.')
l.p('The fourth servo position lead passes through a 47k/47k divider and 100 nF capacitor at the ADC. Nominal ratio = 0.5; low-source-impedance time constant is 23.5k × 100 nF = 2.35 ms. Verify actual voltages, loading and ADC response. D2 uses an NC dry contact to ground with internal pull-up. The physical DC disconnect remains independent.')
l.call('Do not use a solderless breadboard for motor current. Never expose mains wiring. Keep wiring outside moving joints; the arm can drop when power is removed.')
l.end()

# 9
l=Layout(9,'08 | Arduino firmware','Measured endpoint mapping, bounded commands and fault supervision')
l.table(['Module','Purpose'],[
('RehabArm.ino','Hardware adapter: Servo library, serial parser, stop input, telemetry and demo sequencing.'),
('control.hpp','Portable motion core: calibration validation, state machine, rate-limited command, feedback range and tracking timers.'),
('calibration.hpp','Measured pulse and ADC endpoint mapping; supplied deliberately disabled with invalid endpoints.'),
('ServoCalibration.ino','One unloaded servo bench utility; bounded pulse steps and raw ADC logging.')],[170,352])
l.h('Motion model')
l.p('Position is linearly mapped between two calibrated ADC readings, with sign determined by endpoints. The same measured angle bounds map to a commanded pulse width. Every 20 ms, the command changes by at most 0.30 degrees (15 degrees/s); a late loop never catches up in one jump. Positional servos run their own internal feedback loop; Arduino supervises the feedback, not a patient-facing torque loop.')
l.h('State and commands')
l.table(['State / command','Behavior'],[
('DISARMED / ARM','No output. ARM requires valid config, closed loop and sensed angles in bounds. Starts at sensed pose.'),
('ARMED / MOVE, HOME, DEMO','Reject out-of-range commands; interpolated motion. Demo waits for sensed settling and a 1 s hold.'),
('STATUS','Reports state, fault, command angles, estimates and raw ADC values.'),
('FAULT / STOP','Latch fault on stop open, STOP, implausible ADC, or sustained tracking error greater than 12 degrees for 800 ms after startup grace. Detach outputs.'),
('CLEAR','Closed loop needed; returns DISARMED. A separate ARM command is required.')],[171,351],size=9.5,leading=12)
l.p('Commands: ARM, HOME, MOVE yaw shoulder elbow, DEMO, STOP, CLEAR, STATUS. Serial monitor 115200 baud, newline termination.',10.5,14)
l.end()

# 10
l=Layout(10,'09 | Calibration and commissioning','The code cannot enable movement with the factory calibration file')
l.h('Commissioning workflow')
for title,s in [
('1. Measure and fit','Measure case, shaft offset, horn rise, mount pattern and bearing fit. Print interface coupon first. Secure the base; complete mechanical clearance and wire-routing checks.'),
('2. Test one servo','Use the calibration sketch with only one unloaded horn. Confirm feedback voltage and divider response; use the regulated external motor rail and physical cutoff. ARM at 1500 us and use SET commands in <= 25 us steps, only within 1100-1900 us.'),
('3. Index mechanical home','With support and power removed between changes, position the horn and links to yaw 0, shoulder 75, elbow 40 degrees. Use a protractor or a jig to measure actual shaft/link angle. Verify sign, no binds and no forced endpoints.'),
('4. Record endpoint mapping','Measure each physical low/high angle, associated pulse (us) and raw ADC. Repeat midpoint checks. If any joint cannot reach intended bounds, adjust geometry and firmware consistently. No fictional endpoints are valid for real motion.'),
('5. Enable and verify','Enter measured endpoints in calibration.hpp and set calibrated=true only after checks. Compile and upload the main sketch for Uno. With rail current-limited and support in place, verify STATUS, ARM, small one-axis steps, HOME and only then DEMO.')]:
    l.p(f'<b>{title}</b><br/>{s}',10.9,15.1)
l.h('Calibration equations')
l.p('Let aL, aH be measured ADC endpoint codes; qL, qH are physical angles. Estimated q = qL + (qH - qL)(a - aL)/(aH - aL). Command pulse is uL + (uH - uL)(q - qL)/(qH - qL). Endpoint signs may reverse. Measured geometry is essential because internal sensor output does not prove horn or rail alignment.')
l.call('Do not treat the sample test calibration as hardware data. The CSV worksheet is intentionally blank. A stop fault detaches pulses, not physical power; the arm may move under gravity.')
l.end()

# 11
l=Layout(11,'10 | Digital verification','Executed CAD and host logic checks; synthetic motion data')
l.table(['Verification','Result'],[
('STEP solids','15/15 valid, re-import volumes matched source.'),
('STL meshes','15/15 finite, nondegenerate, closed welded-edge incidence.'),
('CAD interference','27 sampled joint poses; no inspected overlap above 0.1 mm³.'),
('Host control tests','18 logic checks + 2 mock sketch integration checks passed.'),
('Target Arduino compilation','Not performed (AVR toolchain not installed).'),
('Physical hardware tests','Not performed.')],[198,324],size=9.6,leading=12)
l.img('simulation.png',275)
l.p('<b>Host simulation:</b> Fictional first-order plant (0.15 s response constant), same controller code, mock ADC and endpoint maps. Normal demo completed at 12.40 s with 2.50-degree maximum command/estimate difference. With yaw artificially blocked at 1.20 s, tracking fault latched at 2.70 s; maximum difference 24.00 degrees. These are simulated outcomes, not servo performance measurements.',10.6,14.3)
l.end()

# 12
l=Layout(12,'11 | BOM, next steps and sources','Purchased components, remaining verification and intellectual honesty')
l.table(['Category','Purchased items / planning specification'],[
('Electronics','Arduino Uno R3; 3 D125F feedback servos with stock horns; regulated 5 V adapter (provisional 5 A); rated DC disconnect, NC dry contact, fused distribution, wires, 6 × 47k, 3 × 100 nF, optional bulk capacitor.'),
('Mechanical','2 × 608 bearings; M4 base/yoke hardware, M3 servo/ring/retainer and rod hardware, M8 smooth-grip pivots, PTFE shims, anchors, cable straps and support/catch.'),
('Fabrication','15 distinct CAD parts exported; 14 assembled part types plus one interface fit coupon. PETG provisional; verify print and real fastener fit.')],[124,398],size=9.6,leading=12.3)
l.h('Remaining bench verification')
l.p('Print and measure coupon; check alignment and retention; compile both real Uno sketches; verify one-servo voltage/current and ADC endpoints; measure unloaded angle/tracking; test stop input and physical power cut while supported; perform five supervised no-payload cycles only after preceding tests pass. The repository includes a 12-check bench plan, with results marked not run.',10.5,14)
l.h('References')
for s in [
'[1] Adafruit, D125F analog feedback standard-size servo #1404 and product datasheet. https://www.adafruit.com/product/1404 ; https://cdn-shop.adafruit.com/product-files/1404/D125F_Servo_Data.pdf',
'[2] Arduino, Uno R3 technical overview. https://docs.arduino.cc/hardware/uno-rev3/',
'[3] Arduino, Servo motor basics and Servo library. https://docs.arduino.cc/learn/electronics/servo-motors/ ; https://github.com/arduino-libraries/Servo',
'[4] SKF, 608 deep groove ball bearing dimensions. https://www.skf.com/hr/products/rolling-bearings/ball-bearings/deep-groove-ball-bearings/productid-608']:
    l.p(s,9.2,12,after=4)
l.p('<b>Portfolio integrity:</b> AI-assisted digital prototype for Yashmith Gunti. Claim only the verification personally performed; update the report with actual photos, measured values and build revisions if the prototype is fabricated.',10,13.2)
l.end()
c.save()
print(P)
