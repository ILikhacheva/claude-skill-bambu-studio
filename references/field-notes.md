# Field notes

Optional reading. This is experience from several months of printing on one Bambu Lab H2S, not measurements across printers. Part 1 is about Bambu Studio and should hold for any printer. Part 2 is the H2S; on another model treat it as a starting point and say so to the owner.

## Contents
- Part 1, Bambu Studio: flipping parts, where settings live, cutting, orientation, supports, brim, speeding a print up
- Part 2, H2S: materials, false clumping alarms, recovery after a blob, AMS, first layer, lithophanes, upkeep

## Part 1: Bambu Studio, any printer

### Flip a part with "Place on face", never with the Rotate field

The Rotate field in the move panel is relative. When the object's matrix does not reduce to a turn around one axis, Studio shows 0/0/0 and adds whatever you type to the current rotation. Dragging the gizmo leaves a fraction of a degree behind.

Right click → Place on face rebuilds the matrix from the chosen face.

Check the tilt before printing: unzip the `.3mf` and read the instance `transform` in `3D/3dmodel.model`, section `<build>`.

```
<item objectid="58" transform="-0.999993269 0 0.00366893793  0 1 0  -0.00366893793 0 -0.999993269  ..."/>
```

A clean 180° flip around Y is `-1 0 0 / 0 1 0 / 0 0 -1`. Any off-diagonal value is a tilt: `asin(value)` in degrees, times the part length, is how far the far end lifts off the bed. The line above is a 0.21° tilt.

Why it matters: flush multi-colour inlays (letters, logos) are 0.3–0.5 mm deep and the panel prints face down. A 0.2° tilt over 115 mm moves the bottom by 0.4 mm, more than the inlay is thick. In the case this note comes from, the letters near one edge landed in the first layer and the rest printed into air as loose crumbs dragged around by the nozzle. To the owner it looked like "the printer stopped printing the coloured letters halfway".

After the fix: the bottom is at Z = 0.000 along the whole part, and the layer 1 preview shows every inlay at once.

### Where settings live
- Chamber temperature: Process → Cooling. Bed temperature, first layer and later layers: Filament settings.
- Brim is per object (right click → brim type), not part of the model.
- "Merge to single mesh?" Answer No when parts need different infill, brim or supports.
- Studio's logs are encrypted (`.enc`), and so is the `_enc.tar` export from the printer. Only Bambu support can read them.

### A part that does not fit: Cut
- Cut dialog: keep both halves, add connectors. Dovetail for joints under tension, pins for static ones: Ø4 mm × 6 mm deep, two per joint so the halves self-align.
- Cut along ribs, not through a solid slab (double walls in the seam), not through the narrowest or most loaded section.
- After printing: sand the pin holes lightly before pressing in, dry-fit, then cyanoacrylate along the seam. PLA shrinks 0.2–0.3 %, enough to turn a snug fit into no fit.

### Orientation
| Part | Lay it | Why |
|---|---|---|
| long and flat | flat, long side along X | corners lift less |
| thin posts sticking out | posts up | no supports on the posts |
| tall and narrow (over 2× its width) | on its base, 8 mm brim | stability |
| thread or mating surface | facing up or sideways | the bottom face takes the bed texture |
| part of a kit | as supplied | kit authors pre-orient |

Mirror in Studio (right click → Mirror) for left/right pairs instead of loading a second file. Scale paired parts by the same percentage.

### Supports
| Overhang | Choice |
|---|---|
| under 45° | none |
| 45–60° | none on PLA |
| over 60°, horizontal pins | tree (organic), from the bed only, threshold 30° |
| bridges over 50 mm | normal supports |
| PETG | normal supports; tree supports separate badly from PETG |

### Brim
| Situation | Brim |
|---|---|
| long flat part over 150 mm | 5–8 mm, outer only |
| tall narrow part, glossy or difficult filament | 8 mm |
| small part with little contact area | 5 mm |
| large stable part | none, or mouse ears |
| ABS, PA-CF | 10 mm |

### Making a print shorter, largest saving first
1. Lightning infill 8–10 % instead of gyroid 15 % for unloaded parts.
2. Two walls instead of three on decorative parts.
3. 0.28 mm layers for prototypes.

Leave alone: walls on loaded parts (3 minimum), top layers on visible faces (5 minimum), first-layer settings, PLA cooling.

Compare the variants with a CLI slice instead of estimating.

## Part 2: H2S

### Materials that worked
| Material | Nozzle | Bed | Chamber | Outer wall | Fan | Brim |
|---|---|---|---|---|---|---|
| Bambu PLA Basic | 220 | 55 | off (0) | 50 mm/s | 80–100 % | 5 mm |
| Bambu PLA Matte | 220 | 55 | off (0) | 50 mm/s | 100 % | 5 mm |
| third-party PLA+, silver/metallic | 225–230 | 65 first layer, 55 after | off | up to 50 mm/s | 80 % | 5–8 mm |
| glossy black PLA | 220 | 55 | off | 40–50 mm/s | 80–100 % | 8 mm |
| PETG, PETG-CF | 240 (CF 260–270) | 70–80 | up to 45 | 30–40 mm/s | 30–50 % | 8 mm |
| TPU 95A | 230 | 45 | off | 25 mm/s | 50 % | as needed |
| ABS / ASA | 255–270 | 90–100 | up to 65 | 40 mm/s | 0–30 % | 10 mm |
| PA-CF / PAHT-CF | 290–300 | 90–100 | up to 65 | 40 mm/s | 30 % | mouse ears |

- PLA with the chamber heated softens and sags. Chamber temperature 0 for every PLA.
- Stiff third-party silver PLA+: lower max volumetric speed from 12 to 10 mm³/s, otherwise the AMS slot overloads. Feeding it through the external port also helps.
- TPU: not through the AMS. Carbon-filled filaments: hardened nozzle. Nylon: dry the spool 4–6 h at 80 °C first.
- Every new spool, third-party ones especially: flow dynamics calibration, then pressure advance if corners ghost.

### False "hotend clumping" alarms (HMS 0C00-0300-0002-001C)
The detector misfires on glossy, metallic or mirror-like PLA, on repeating top-layer patterns (logos, textures) and with a dirty camera lens. If the alarm repeats at the same spot and there is no blob to see:
- Settings → Print Options → Nozzle Clumping Detection: Medium → Low (Off for one supervised diagnostic run).
- Turn the part 90°, move it from the edge to the centre, replace mouse ears with a solid 8 mm brim, switch ironing off on glossy filament.
- Wipe the camera lens with a lint-free cloth.

### A real blob
- The built-in "Clean Nozzle" clears the inner channel only. Heat the nozzle with the printer's own heater (230 °C PLA, 250 °C PETG, 260 °C PA), take the softened blob off with tweezers, then a brass brush. No steel tools, and no heat gun on an assembled toolhead: there is a rubber bumper beside the nozzle that melts.
- Then run Nozzle Cold Pull Maintenance.
- After any work on the hotend: Nozzle Offset Calibration. Skipping it brings the bad first layer and the blob back.

### AMS
- "Slot motor stalled" (HMS 0700-2300-0002-0012) after a blob or a snapped filament: a stub is clamped in the toolhead extruder. Heat the nozzle, release the PTFE fitting on top of the toolhead, cut the filament, pull the long end back through the AMS by hand (the slot motors can be back-driven), push the stub through with fresh filament via Load Filament, then cold pull.
- "Slot overloaded" (HMS 0700-6000-0002-0001): check for a stiff third-party spool (see the volumetric speed note), a tangled spool, or damp deformed filament.
- Orange parts on the machine are the ones meant to be handled by the owner.

### First layer lifts on third-party PLA+
Usually fingerprints on the textured plate, not temperature. In order: wipe the bed with IPA before every batch; 8 mm outer brim; first-layer bed 65 °C; first layer 0.24 mm at 30 mm/s; place the part in the centre.

### Small parts knocked off mid-print
Print small parts on their own plate, each with a brim. Do not run one plate for more than 12–15 hours unattended: one failure takes the whole plate with it.

### Lithophanes
- Layer 0.08 mm, 4 walls, sparse infill 100 % rectilinear.
- Top shell layers 0 and bottom shell layers 0. The defaults break the thickness-to-tone mapping.
- Outer wall 40 mm/s for PLA Basic, 50 mm/s for Matte. No supports, 5 mm outer brim, one spool.
- Matte reads better for portraits, Basic for backlit logos and silhouettes.

### Upkeep
| When | What |
|---|---|
| before every batch | wipe the bed with IPA |
| every new spool | flow dynamics calibration |
| about every 10 prints | brass brush on the cold nozzle |
| monthly | cold pull maintenance |
| after any toolhead work | nozzle offset calibration |
| about every 30 prints | clean the camera lens |
