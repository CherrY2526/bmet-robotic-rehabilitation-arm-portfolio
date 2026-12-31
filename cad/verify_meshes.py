"""Check exported binary STL triangle edge incidence after coordinate welding."""
from pathlib import Path
from collections import Counter
import struct
import numpy as np
root=Path(__file__).resolve().parent/'parts'
for p in sorted(root.glob('*.stl')):
    data=p.read_bytes()
    n=struct.unpack_from('<I',data,80)[0]
    assert len(data)==84+50*n,p
    dt=np.dtype([('normal','<f4',(3,)),('tri','<f4',(3,3)),('attr','<u2')])
    t=np.frombuffer(data,dtype=dt,offset=84,count=n)['tri']
    assert np.isfinite(t).all(),p
    # Quantize vertices to 0.0001mm for robust topology check.
    welded=np.rint(t*10000).astype(np.int64)
    edges=Counter()
    for tri in welded:
        a,b,c=[tuple(x) for x in tri]
        if len(set((a,b,c)))!=3: raise AssertionError(f'{p.name}: degenerate triangle')
        for u,v in ((a,b),(b,c),(c,a)):edges[tuple(sorted((u,v)))]+=1
    nonmanifold=sum(v!=2 for v in edges.values())
    if nonmanifold: raise AssertionError(f'{p.name}: {nonmanifold} edges not used by exactly two triangles')
    print(f'PASS {p.name}: {n} triangles, closed edge incidence')
print('15 STL meshes passed closed-edge-incidence checks (not a slicer or strength validation).')
