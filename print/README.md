# Print the basilica

[Film](../README.md) · [**Download the model · 3MF, 20 MB**](Sagrada_Familia_1-1050.3mf?raw=true) · [With open nave and doors · 3MF, 18 MB](Sagrada_Familia_1-1050_interior.3mf?raw=true) · [Pipeline scripts](../tools/print) · [Source credits](../CREDITS.md)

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

## Open nave and doors that bring out a note

| Doors closed | Doors pulled out, with the note | Cut along the nave | Cut across at arcade height |
|:---:|:---:|:---:|:---:|
| [![Doors closed](preview_doors_closed.jpg)](preview_doors_closed.jpg) | [![Doors pulled out](preview_doors_out.jpg)](preview_doors_out.jpg) | [![Section along the nave](preview_nave_section.jpg)](preview_nave_section.jpg) | [![Plan cut of the nave](preview_nave_plan.jpg)](preview_nave_plan.jpg) |

[![The model with the trimmed base](preview_trimmed_base.jpg)](preview_trimmed_base.jpg)

A second version of the model has the main door of the Glory façade open and a nave behind it. Its base is trimmed to the building, 95.8 × 116.9 mm in place of 120 × 120 mm, and the school, which stands apart at the Passion side, is taken off so that the podium is flat there. A separate piece carries the doors on a tray that slides along the nave floor. A rolled note lies on the tray behind the doors, so pulling the doors out brings the note with them. The tray is orange in the renders only so it can be seen.

The door piece is the part of the façade that the doorway removed, made a tight sliding fit: 0.10 mm clear of the doorway at each side and 0.15 mm under the pointed top. Printed parts vary by about that much, so expect to sand its edges lightly, or to scale the tray a per cent or two in X if it comes out loose. Its foot is relieved by 0.2 mm where the first layers spread on the bed. With the tray pushed home, the door, its frame, the lintel and the tympanum look as they do in the plain model. Two things are added on top. The leaves carry rows of raised dashes, standing in for the raised lettering that covers the real bronze doors. The stepped triangle in the tympanum is deepened to 0.3 mm, because the source relief is too shallow to print. These features are 0.3 to 0.5 mm in size, so on a 0.4 mm nozzle they print as texture, not as crisp shapes. 0.12 mm layers sharpen them.

| File | What it is |
|:---|:---|
| [Sagrada_Familia_1-1050_interior.3mf](Sagrada_Familia_1-1050_interior.3mf?raw=true) | The model with the door open, the nave carved out and the base trimmed, 95.8 × 116.9 × 169.2 mm. |
| [door_tray.3mf](door_tray.3mf?raw=true) | The doors on their tray, 11 × 57 × 11 mm, lying as it prints. |
| [interior_test.3mf](interior_test.3mf?raw=true) | The porch, the door and the first two bays, 26 × 29 × 27 mm, open at the top, plus a tray. Print this first. |

| | |
|:---|:---|
| Door | 6.8 mm wide and 11 mm tall with a pointed top, between the two central porch columns |
| Central nave | 9.6 mm wide and 55 mm long, ending in a round apse with an altar. The vault is 44 mm above the floor, and 21 mm in the first bay under the façade towers |
| Aisles | One each side, 11.4 mm wide, vault 23 mm above the floor |
| Columns | Six free-standing each side, 2.6 mm across, 7 mm apart, carrying pointed arcade arches |
| Windows | Five each side high in the nave walls, 1.4 mm wide, for light |
| Note | Rolled to 6 mm across or less, up to 42 mm long. A strip of paper 40 mm wide and about 150 mm long rolls that small |

**Print.** Supports stay off for all three files. Every ceiling inside is a 45° pointed arch. Print the test piece first, with the same filament and settings as the model. It takes about an hour and shows whether the columns come out clean and whether the tray slides freely between the porch columns. The test file holds two objects. If Bambu Studio asks whether to load it as a single object with multiple parts, answer No. The tray is a six-minute print on its own and can be a different colour.

**Load.** Lay the rolled note on the tray between the two rails. Slide the tray in through the door until its front bar meets the low wall at the edge of the esplanade. The bar then stands 0.35 mm proud of the front edge of the trimmed base. The doors then fill the doorway, level with the façade around them.

**Reveal.** Pull the bar. If the door piece ends up a little loose in the doorway, the tray can slide out when the model is tipped forward, and a dot of removable putty under the bar holds it for wrapping.

The tray is optional. Without it the doorway stands open and the note can lie on the nave floor.

The interior is cut into the finished mesh with exact solid operations, by [9_interior.py](../tools/print/9_interior.py). Every dimension is a constant at the top of that script.

| Check | Result |
|:---|:---|
| Model with interior | 1,584,646 triangles, one watertight body, 307.6 cm³ |
| Volume removed for the nave | 45.1 cm³ |
| Volume removed by trimming the base and taking off the school | 12.0 cm³ |
| Trim planes | pass through street and podium only, at most 4.5 mm high. The flight of steps at the Passion façade is kept whole |
| Where the school stood | flat podium at 4.375 mm |
| Thinnest wall left around the nave and aisles | 1.8 mm at one spot, 2.25 mm or more over 99 % of the surface |
| Carved space that breaks through to the outside, other than the door and windows | none |
| Tray seated, against the model | no overlap |
| Tray pulled straight out 62 mm in 0.5 mm steps, also shifted 0.08 mm to either side | no overlap |
| Door piece in the doorway, measured | 0.10 mm clear each side, 0.15 mm under the top. Overlaps when shifted 0.11 mm sideways |
| Tray pushed further in | stopped by its bar |
| A 6 × 40 mm roll on the tray, in place and pulled out | no overlap |
| Mid-air starts and overhangs in the carved region, before and after | unchanged. The same 65 specks from mesh simplification in both, the largest 0.16 mm², and no added overhang |
| Loads in PrusaSlicer as | 95.8 × 116.9 × 169.23 mm, manifold, 1 part |
| Test slice in PrusaSlicer 2.7.2, generic settings, no supports | 845 layers, 141 cm³ of filament (about 175 g of PLA), estimated 21 h 56 min. With the full 120 mm base it was 147 cm³ and 22 h 42 min |
| Test piece and tray in the same slicer | 6.6 cm³ of filament, estimated 64 min at generic speeds |

These are checks on the geometry. Neither the model nor the tray has been printed yet, which is the reason for the test piece.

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

The scripts need Python 3 with `bpy`, `numpy`, `scipy`, `scikit-image`, `trimesh`, `pymeshlab`, `manifold3d` and `Pillow`, and about 10 GB of memory. On Linux, `pymeshlab` also needs the `libopengl0` system package. Intermediate files are written to the current directory, so work in a scratch folder inside the repository.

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
python3 ../tools/print/9_interior.py model_mesh.npz out Sagrada_Familia_1-1050
python3 ../tools/print/10_check_interior.py model_mesh.npz out/Sagrada_Familia_1-1050_interior_mesh.npz
python3 ../tools/print/11_render_interior.py out out/preview
```

Step 5 also writes an 80 MB STL, which is not kept in the repository. The base size and every tolerance are constants at the top of [3_solidify.py](../tools/print/3_solidify.py). `SCALE` is set at the top of each script and must be changed in all of them together.

The model derives from the film's geometry and carries the same [credits and licences](../CREDITS.md).
