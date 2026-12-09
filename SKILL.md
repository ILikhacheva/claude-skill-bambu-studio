---
name: bambu-studio-cli
description: Use when someone with a Bambu Lab printer (A1, A1 mini, P1P, P1S, P2S, X1 Carbon, X1E, H2S, H2D and the other models Bambu Studio lists) needs print time, filament grams, whether supports are needed or whether a part fits, for an .stl or .3mf, without opening the Bambu Studio GUI. Also when slicing from the command line, comparing settings variants by numbers, batch-checking 3MF files, re-slicing a downloaded 3MF for a different printer, or when a Bambu Studio CLI slice shows 0 g, a suspicious time, or return code -5, -17 or -50. Unofficial, not affiliated with Bambu Lab.
---

# Bambu Studio from the command line (unofficial)

Bambu Studio's executable can slice without its window and report time, grams, warnings and bed fit in about a second. The catch is that it reports "Success." and exit code 0 for slices that are wrong. This skill is the working recipes plus an acceptance check that tells a usable slice from a silent failure.

Not affiliated with or endorsed by Bambu Lab. Needs Bambu Studio installed, started at least once, and Python 3. Nothing here talks to the printer: the owner starts prints from the GUI.

**Measured on:** Bambu Studio 02.08.02.60, macOS, slicing for A1, A1 mini, P1S, P2S, X1 Carbon, X1E, H2D and H2S. Windows, Linux and the other printers (A2L, H2C, H2D Pro, P1P, X1, X2D) were not run; say so when it applies.

## The rule

Quote time, grams or fit to the owner only after this prints `PASS`:

```bash
python3 "$SK/slice_check.py" <outputdir> "<printer model>"
```

Every row below ended with exit code 0 and "Success." from the slicer:

| What went wrong | What the numbers looked like |
|---|---|
| No presets given for a bare STL | sliced for a nameless 200×200 bed, 0 g |
| Studio's preset files loaded as they are | 0 g, 1h 4m instead of 30m |
| Machine preset without its start G-code templates | total time 7 minutes short, everything else plausible |
| Filament preset made for another printer | 25m 57s instead of 30m 41s |
| Downloaded 3MF re-sliced for your printer, one filament slot left as it was | 58m instead of 45m |
| Part left below the bed after a rotation | time roughly halved |
| Sliced for the wrong printer (a downloaded 3MF as it is) | another machine's time |

The third row is the one an unaided attempt lands on: it resolves preset inheritance by hand, gets a believable weight, and reports a time that is short by the whole pre-print routine.

Before the verdict the checker prints the settings that were really applied (presets, bed type, layer, walls, supports, brim). Compare them with what you meant to slice. On `FAIL`, fix the cause named in the line and slice again; do not pass the numbers on with a caveat.

## Steps

`SK` is the `scripts` folder next to this file. Use absolute paths and a fresh output folder per slice.

```bash
SK=<this skill's folder>/scripts
B=$(python3 "$SK/studio.py" binary)
```

1. **Which printer and which filament.** Ask the owner if either is not stated; do not infer the printer from the file. Two PLA presets for the same printer gave 22m 38s and 33m 52s for one part. `python3 "$SK/find_presets.py"` lists machine presets (with nozzle size) and the printer model of each.
2. **Model size and health:** `"$B" --info /abs/model.stl` gives size in mm, `manifold`, volume. Run it from a scratch folder, it writes a `result.json` where it stands.
3. **Slice** with the recipe that matches the input, from `references/cli-reference.md`:
   - bare STL or a CAD-exported 3MF → recipe A (flatten presets, then slice)
   - 3MF project saved for this printer → recipe B
   - 3MF project made for another printer → recipe C

   For a 3MF, `python3 "$SK/project_info.py" /abs/project.3mf` prints the printer it was saved for, its filament slots and the slot each object uses, and with that the recipe.
4. **Check:** `slice_check.py`. `PASS` or fix and repeat.
5. **Answer** with "total estimated time" (it includes heat-up), grams per slot, and the slicer warning if there is one. Say which process and filament presets the numbers are for whenever the owner did not name them (recipes A and C use the machine's defaults: 0.20mm Standard and Bambu PLA Basic), and after recipe C say that the process is now your printer's stock one with whatever author changes the settings line still shows.

Recipe A in full, for orientation (the reference has the variants):

```bash
W=/abs/work; mkdir -p "$W/presets" "$W/out"; cd "$W"
python3 "$SK/flatten_preset.py" printer "Bambu Lab A1 mini 0.4 nozzle" "$W/presets"   # prints the paths and a ready --load-settings/--load-filaments line
"$B" --slice 0 --arrange 1 --ensure-on-bed --check-preset --curr-bed-type="Textured PEI Plate" \
  --load-settings "<machine path>;<process path>" --load-filaments "<filament path>" \
  --outputdir "$W/out" /abs/model.stl > "$W/out/log.txt" 2>&1
python3 "$SK/slice_check.py" "$W/out" "Bambu Lab A1 mini"
```

Try it on `sample/t-bracket.stl` first: expect `PASS`, about 8.4 g, and a "floating cantilever" warning.

## Answering the four questions

| Question | Where the answer is |
|---|---|
| How long? | "total estimated time" in the checker's first line |
| How much filament? | `slot N: … g` lines |
| Supports needed? | `slicer warning: … floating cantilever / floating regions` with supports off. No warning: none needed. When the warning is there, run a second slice with `--enable-support --support-style=tree_organic --support-on-build-plate-only` and report both: the difference is what supports cost. The warning does not say how bad the overhang is; `--orient 1` is worth one more slice to see if another orientation removes it |
| Does it fit? | the slice itself. Return code −50 means it does not. Do not answer from the bed size: some printers exclude a bed corner, two-nozzle printers reach less than the bed, and arrange may rotate a part to make it fit (`references/printers.md`) |

## Mistakes that cost a run

- `--enable-support 1` → the `1` is taken for a file (−3). Booleans are bare or `=0`.
- No `--curr-bed-type` → Cool Plate.
- `--arrange 0` → no object list, fit unchecked.
- Guessing a process or filament name → −17, or a foreign filament. Names come from `find_presets.py "<machine preset>"`.
- One `--load-filaments` entry for a multi-slot 3MF → only slot 1 is replaced.
- Reading exit code or `error_string` as the verdict.
- Scaling one printer's time to another.

## Reference files

- `references/cli-reference.md`: read before the first slice. Recipes A, B, C, overrides, output fields, other commands, return codes, what was not verified.
- `references/printers.md`: read when the part is large, the printer has two nozzles, or the first slice for a printer not in the measured list.
- `references/field-notes.md`: optional. Print-preparation habits and H2S experience (materials, false clumping alarms, blob recovery, lithophanes, the "Place on face" tilt trap). Read when the owner asks how to print something, not for slicing.

An MCP server is not needed for any of this. To watch or control the printer itself (status, camera, pause), free community MCP servers exist; they are separate projects with their own setup and trade-offs.
