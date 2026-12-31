"""Solid validity, STEP re-import, and nominal CAD interference checks.

Only rigid nominal bodies are checked (no wiring, hardware tolerance or physical loads).
"""
from build import *
from itertools import combinations

def bbox_hit(a,b):
    a,b=a.BoundingBox(),b.BoundingBox()
    return all(min(getattr(a,k+"max"),getattr(b,k+"max"))-max(getattr(a,k+"min"),getattr(b,k+"min")) > 0.025 for k in ("x","y","z"))

def pairs(pose):
    items=assembly(*pose)
    results=[]
    for a,b in combinations(items,2):
        n1,s1,_,g1=a; n2,s2,_,g2=b
        if not bbox_hit(s1,s2): continue
        # Reference servo internals and reference horn are separately modeled;
        # only exclude same-axis horn/shaft geometrical mating.
        is_servo_horn=any(n1.startswith(s) and n2.startswith(h) for s,h in [('S1','H1'),('S2','H2'),('S3','H3')])
        if is_servo_horn: continue
        overlap=s1.intersect(s2).Volume()
        if overlap>0.1: results.append((n1,n2,round(overlap,2)))
    return results

if __name__=='__main__':
    poses=[(y,s,e) for y in (-35,0,35) for s in (55,75,95) for e in (15,40,65)]
    for key,shape in parts.items():
        imported=cq.importers.importStep(str(PARTS/(key+".step"))).val()
        assert imported.isValid() and abs(imported.Volume()-shape.Volume())<.05,key
    print("15 STEP files re-imported and verified against source volumes.",flush=True)
    problems=[]
    for pose in poses:
        collisions=pairs(pose)
        print(pose,collisions,flush=True)
        if collisions: problems.append((pose,collisions))
    assert not problems, problems
    print("PASS: 27 sampled poses, no rigid-body overlaps above 0.1 mm^3.")
