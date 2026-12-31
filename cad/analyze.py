"""Numerical design planning only: CAD-derived full-density mass and static gravity moment."""
import math
from build import *
G=9.81
results=[]
for sh in range(55,96,5):
    for el in range(15,66,5):
        elbow_x=L1*math.cos(math.radians(sh))
        tip_x=elbow_x+L2*math.cos(math.radians(sh-el))
        tip_z=AXIS_Z+L1*math.sin(math.radians(sh))+L2*math.sin(math.radians(sh-el))
        shoulder=elbow=0.0
        for n,s,_,g in assembly(0,sh,el):
            if g in ("upper","fore"):m=s.Volume()*DENSITY/1000
            elif n.startswith("S3"):m=.0488
            elif n.startswith("B2"):m=.012
            elif n.startswith("H3"):m=.004
            else:continue
            x=s.Center().x
            shoulder+=m*G*x/1000
            if g=="fore" or n.startswith("H3"):elbow+=m*G*(x-elbow_x)/1000
        # Planning allowances for unmodeled bolts, horn hardware and wiring.
        shoulder+=G*(.020*elbow_x+.015*tip_x)/1000
        elbow+=G*.015*(tip_x-elbow_x)/1000
        results.append((sh,el,tip_x,tip_z,abs(shoulder),abs(elbow)))
with (ROOT.parent/"docs"/"gravity_analysis.csv").open("w",newline="") as f:
    w=csv.writer(f);w.writerow(["shoulder_deg","elbow_flex_deg","tip_radial_mm","tip_z_mm","shoulder_gravity_nm","elbow_gravity_nm"]);w.writerows(results)
stall_low=3.8*9.80665/100
print(f"Static shoulder peak, sampled: {max(r[4] for r in results):.3f} N*m")
print(f"Static elbow peak, sampled: {max(r[5] for r in results):.3f} N*m")
print(f"Published stall torque at 4.8 V: {stall_low:.3f} N*m (not continuous-duty rating)")
print("Assumptions: fully dense PETG 1.27g/cm3; elbow servo 48.8g; bearing 12g; horn 4g; 20g+15g hardware allowances; zero added payload.")
