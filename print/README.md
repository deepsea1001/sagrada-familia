# Print the basilica

[Film](../README.md) · [**Download the model · 3MF, 20 MB**](Sagrada_Familia_1-1050.3mf?raw=true) · [Pipeline scripts](../tools/print) · [Source credits](../CREDITS.md)

| Nativity side | Glory side | Passion and apse |
|:---:|:---:|:---:|
| [![Nativity side](preview_nativity.jpg)](preview_nativity.jpg) | [![Glory side](preview_glory.jpg)](preview_glory.jpg) | [![Passion side](preview_passion.jpg)](preview_passion.jpg) |

A single-piece model for a 0.4 mm FDM nozzle, made from the film's finished basilica at [01:52:13](https://sagrada.krish.sh/watch?frame=2702). These are renders of the mesh, not photographs of a print. The model has not been printed yet.

| | |
|:---|:---|
| Scale | 1:1050 |
| Size | 120 × 120 mm base, 169.2 mm tall |
| Mesh | 1,599,046 triangles, one watertight body, 364.7 cm³ |
| Base | 1.6 mm slab at street level, with the 2.7 mm podium and its stairs on top |
| Building | 18 towers, three façades, cloister, sacristies and the school |

This is the film's imagined completed building, with the Glory façade and its four bell towers. In 2026 the real basilica has its central Jesus tower, but the Glory façade is still under construction.

## Slicing

Open the 3MF in Bambu Studio. It arrives centred, resting on the bed, at the right size.

- **Supports:** off. Overhangs are already built up at 45° and nothing starts in mid-air.
- **Layer height:** 0.20 mm works. 0.12 mm gives cleaner spires and tower louvres.
- **Walls:** 2 or 3, Arachne wall generator, so the spire tips print as single thin lines.
- **Infill:** 10–15 %. The interior is solid in the mesh.
- **Material:** PLA. Keep part cooling high for the upper 6 cm, where layers are only a few millimetres across.
- **Brim:** none needed on a 120 mm flat base.

A test slice in PrusaSlicer 2.7.2 with generic settings (0.2 mm layers, 2 walls, 15 % gyroid, no supports) gave 845 layers and 184 g of PLA. Its time estimate of 23 h reflects conservative generic speeds, not this printer. It shows its general stability advisory for this model (collapsing overhang, thin fragile part, long bridging extrusions). The spires are thin by nature. The overhang figures below are what that advisory refers to.

## What was changed for printing

The film geometry is 2,548 open, intersecting shells. The pipeline rebuilds it on a 0.125 mm grid:

1. **Sealed and filled.** Openings up to 1 mm are closed and every enclosed space is made solid. The nave, aisles, transepts and tower interiors are filled. Courtyards open to the sky stay open.
2. **Openings re-cut.** Louvres, windows and doors that the seal covered are cut back in as recesses 0.75 mm deep.
3. **Thin parts thickened.** Anything narrower than about 0.6 mm in plan is grown by 0.25 mm on each side. Spire tips and finials are therefore blunter than the film's.
4. **Overhangs bracketed.** Material that overhangs by more than a small ledge gets a 45° gusset towards the nearest wall. The arms of the cross have gussets beneath them, and the tops of the louvre recesses are slightly pointed.
5. **Checked from the bed up.** Parts with nothing beneath them get a pillar of up to 8 mm, or are trimmed. This added 9 mm² of pillar footprint and removed 1.5 mm³.
6. **Ground flattened.** The podium top is level, and everything stands on one slab.

## Checks

| Check | Result |
|:---|:---|
| Edges shared by exactly two triangles | 2,398,569 of 2,398,569 |
| Separate bodies | 1 |
| Regions that start printing in mid-air | 0 |
| Material more than 0.45 mm past the layer below | 46.7 mm², summed over 845 layers |
| Material more than 0.60 mm past the layer below | 1.8 mm² |
| Material more than 0.90 mm past the layer below | 0 |
| Loads in PrusaSlicer as | 120 × 120 × 169.23 mm, manifold, 1 part |

Tower heights follow the film model, which agrees with the [2022 LiDAR survey](../outputs/Research/Survey/README.md) within 0.7 m on the eight bell towers the survey covers. That is under 0.7 mm at this scale.

## Rebuild it

The scripts need Python 3 with `bpy`, `numpy`, `scipy`, `scikit-image`, `trimesh`, `pymeshlab` and `Pillow`, and about 10 GB of memory. On Linux, `pymeshlab` also needs the `libopengl0` system package. Intermediate files are written to the current directory, so work in a scratch folder inside the repository.

```sh
mkdir build && cd build
curl -LO https://github.com/krishnerkar/sagrada-familia/releases/download/blender-studies/Barcelona_at_night.blend
python3 ../tools/print/1_export_blend.py Barcelona_at_night.blend
python3 ../tools/print/2_voxelise.py 0.125 shell.npz
python3 ../tools/print/3_solidify.py shell.npz solid.npz
python3 ../tools/print/7_check_layers.py solid.npz
python3 ../tools/print/8_overhang_stats.py solid.npz
python3 ../tools/print/4_mesh.py solid.npz model 1600000
python3 ../tools/print/5_export.py model_mesh.npz out Sagrada_Familia_1-1050
python3 ../tools/print/6_render.py model_mesh.npz out/preview
```

Step 5 also writes an 80 MB STL, which is not kept in the repository. The base size and every tolerance are constants at the top of [3_solidify.py](../tools/print/3_solidify.py). `SCALE` is set at the top of each script and must be changed in all of them together.

The model derives from the film's geometry and carries the same [credits and licences](../CREDITS.md).
