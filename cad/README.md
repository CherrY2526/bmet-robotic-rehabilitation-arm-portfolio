# Mechanical CAD

[Download complete CAD exports](CAD_Complete_Exports.zip). Archive contains **15 individual STEP solids, 15 individual STL meshes, a colored home-pose assembly STEP and a dimensions/mass CSV**. Extract in a folder; STEP imports into Fusion, SOLIDWORKS, FreeCAD, or other STEP-compatible CAD software. STL meshes use mm and are intended for slicer preview, not proof of printability. P15 is a fit-test coupon, not part of final assembled arm.

The design is editable in `build.py` (CadQuery 2.7). Install dependencies in a dedicated environment:

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python build.py
python check_geometry.py
python verify_meshes.py
python analyze.py
python render.py
```

`render.py` makes lightweight geometry previews. `studio_meshes.py` and `studio_blender.py` are optional studio render tools for Blender 4.3, requiring a local renderer.

## Nominal dimensions and coordinate convention

- Base footprint 150 × 130 mm; deck top 41 mm; rotor top 58 mm (using nominal horn rise).
- Shoulder axis 106 mm above base; shoulder to elbow 85 mm; elbow to marker 65 mm.
- Base yaw around world Z; shoulder absolute pitch rises from local horizontal; elbow flexion subtracts from the shoulder pitch. Home yaw 0°, shoulder 75°, elbow 40°. Firmware bounds yaw ±35°, shoulder 55–95°, elbow 15–65°.
- D125F nominal body 39.3 × 19.4 mm; mounting slot pitch 48.3 × 10 mm, servo mount opening 40.5 × 20.6 mm, adjustable slots. Shaft offset 9.8 mm and output-face rise 12 mm assumed: measure and revise.
- 608 bearing nominal OD 22 mm, bore 8 mm, width 7 mm; 22.3 mm CAD clearance bore. No retained bearing or horn fastener fit is proven until checked on physical parts.

CAD assembly contains simplified purchased component envelopes, not detailed proprietary models. No cable, fastener, shim tape, hardware motion limits, stress/deflection, or patient-contact geometry is modeled. Read [build guide](../docs/BUILD_GUIDE.md) before attempting fabrication.
