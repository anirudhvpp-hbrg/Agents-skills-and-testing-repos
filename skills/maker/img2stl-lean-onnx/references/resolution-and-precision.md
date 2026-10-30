# Resolution, precision, and what actually costs accuracy

Decision depth for the lean image-to-STL chain. Every number here was measured on one image
(`chair.png` from the TripoSR examples), one box (RTX 4050 Laptop, 4 GB VRAM, 16 GB RAM), fp16 and fp32
ONNX through onnxruntime-directml 1.24.4, opset 17.

## The four configurations

| Configuration | Disk | Peak RSS | Time | Triangles | Mesh volume |
|---|---|---|---|---|---|
| fp16, res 256 | 973 MB | 1.24 GB | 8.9 s | 110,048 | -0.09310 |
| fp16, res 512 | 973 MB | 1.73 GB | 38.9 s | 454,468 | -0.09262 |
| fp32, res 256 | 1.82 GB | 2.07 GB | 23.3 s | 109,012 | -0.09325 |
| fp32, res 512 | 1.82 GB | 2.53 GB | 51.8 s | 455,008 | -0.09270 |

Default to fp16 at res 256. It is the only configuration that is inside both a 2 GB disk preference
and a 4 GB RAM preference at once, and the other three buy less than 1% of the surface.

## How to decide, in order

1. **What is the part for?** FDM printing: the nozzle is the accuracy floor. The whole fp16 gap is
   0.05 mm on a 100 mm print, an eighth of a 0.4 mm nozzle, so fp32 is invisible. Pick fp16 and stop.
2. **Is the surface visible at the print scale?** Detail smaller than the nozzle is not printable, so
   res 512 only matters for a part with sub-millimetre features printed on a resin machine.
3. **Is disk or RAM tight?** fp32 costs 837 MB of disk and 0.83 GB of RAM for 0.16% of volume.
4. **Is the object known from the front only?** Then none of the above matters. See below.

## The measurement floor trap

Mesh-to-mesh distance is easy to compute and easy to misread. Point-sample both surfaces, take
nearest-neighbour distances, and the answer is dominated by your sample density, not by the meshes.

Always run one mesh against ITSELF with the identical metric. Measured here with 20k samples per side:

| Pair | Mean surface distance | Verdict |
|---|---|---|
| one mesh vs itself | 0.00476 | the floor |
| fp16 res 256 vs fp16 res 512 | 0.00490 | at the floor |
| fp32 res 256 vs fp32 res 512 | 0.00488 | at the floor |
| fp16 res 512 vs fp32 res 512 | 0.00490 | at the floor |

All four rows are the same number. The honest statement is "indistinguishable at this resolution of
measurement", not "0.28 mm of drift". To compare them properly, compare the density fields (which have
no sampling noise) or the enclosed volume, which is what the table above does.

## The control that must come first

Before trusting any fp16 drift figure, compare the fp32 ONNX graph against torch fp32 on identical
points:

| Metric | Result | Rules out |
|---|---|---|
| correlation | 1.00000000 | wrong graph or wrong weights |
| mean absolute difference | 0.000094 | a lossy export |
| occupancy IoU at threshold 25 | 1.000000 | coordinate or axis flip |

If this is not exact, stop and fix the export. Otherwise every difference you measure later is the
model's, which is the only condition under which the numbers mean anything.

## Where accuracy actually stops

Precision moves the surface 0.16%. Resolution moves it 0.59%. Neither is the error that matters: a
single photograph does not contain the far side of the object, and the network invents it. Turning
resolution up renders the same guess more finely.

Levers ranked by what they give:

1. **More views of the same object** (4-8 around it). Adds information. Needs a multi-view model
   (InstantMesh and similar), not a bigger number in this pipeline.
2. **Photogrammetry or a 3D scan** for a physical part already in hand. Reconstructs instead of
   inventing. Meshroom is the free path.
3. **Resolution**, 256 -> 512. 0.59% of volume, 4.1x the triangles, 4.4x the time.
4. **Precision**, fp16 -> fp32. 0.16% of volume, 837 MB.

For an engineered part, a photo is the wrong instrument at any precision; that is a CAD problem.
State this in the UI or the proposal, or the first person who turns the object around will conclude
the tool is broken.

## Timing shape

The stage split scales unevenly, which is why "make it faster" has exactly one answer:

| Stage | res 256 | res 512 | Scales with |
|---|---|---|---|
| encode the photo | 2.39 s | 2.50 s | nothing (fixed 512x512 input) |
| density grid | 1.19 s | 8.25 s | points, i.e. res^3 |
| marching cubes | 0.91 s | 7.60 s | voxels, i.e. res^3 |
| repair | 2.93 s | 14.96 s | surface area, i.e. res^2 |
| grid build + STL write | 1.48 s | 5.59 s | res^3 |

The neural network is not the bottleneck at any setting. If res 512 is too slow, cut resolution; no
amount of engine work will help.

A cold first call in a fresh process costs far more than the warm number (15.06 s vs 0.59-1.34 s for
the same graph) because the DirectML device initialises on first use. Warm up once and time after.
