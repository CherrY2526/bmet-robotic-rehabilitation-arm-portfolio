"""Prepare temporary geometry and manifest for Blender studio renders."""
from build import *
import tempfile
import sys
out=Path(sys.argv[1]);out.mkdir(exist_ok=True)
def write_group(label,items):
    result=[]
    for i,(name,solid,rgb,g) in enumerate(items):
        p=out/f"{label}_{i:02d}.stl"
        exporters.export(solid,str(p),tolerance=.15,angularTolerance=.25)
        result.append({"name":name,"mesh":str(p),"rgb":rgb})
    return result
normal=assembly()
ex=[]
for n,s,c,g in normal:
    dz=0;dy=0;dx=0
    if n.startswith("P01"):dz=-42
    elif n.startswith("P03"):dz=-23
    elif n.startswith("P04"):dz=15
    elif n.startswith("S1"):dz=16
    elif n.startswith("H1"):dz=27
    elif n.startswith("P05"):dz=43
    elif n.startswith("P02"):dz=0
    else:
        dz=65
        if g=="upper" or n.startswith(("H2","S3","B2")):
            dz+=18
            if n.startswith("P07"):dy=-35
            elif n.startswith("P08"):dy=35
            elif n.startswith("S3"):dy=-49
            elif n.startswith("B2"):dy=47
        if g=="fore" or n.startswith("H3"):
            dz+=51;dx+=25
            if n.startswith("P11"):dy=-22
            elif n.startswith("P12"):dy=22
    ex.append((n,s.translate((dx,dy,dz)),c,g))
manifest={"home":write_group("home",normal),"exploded":write_group("exploded",ex),
          "parts":[{"name":k,"mesh":str(PARTS/(k+".stl")),"rgb":[.12,.53,.55]} for k in parts]}
(out/"manifest.json").write_text(json.dumps(manifest))
