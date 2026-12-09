# Bambu Studio command line: reference

Everything here was obtained by running the commands on Bambu Studio 02.08.02.60, macOS (Apple silicon), and re-run on 2026-12-07, except two items marked "2026-11-26, H2S only". Items measured on one printer say so. The last section lists what was not tried. Windows and Linux were not run at all.

## Contents
- Setup
- Recipe A: a bare model (STL) for your printer
- Recipe B: a 3MF project saved for your printer
- Recipe C: a 3MF made for another printer
- Supports, brim, orientation
- Overriding settings
- What the output folder holds
- How close to the GUI
- Other commands
- Return codes
- Not verified

## Setup

```bash
SK=<folder of this skill>/scripts
B=$(python3 "$SK/studio.py" binary)      # Bambu Studio itself; there is no separate CLI tool
python3 "$SK/find_presets.py"            # machine presets installed, with the printer model of each
```

`studio.py` looks in the default install locations. If it fails, set `BAMBU_STUDIO_BIN` (full path of the executable) and `BAMBU_STUDIO_CONFIG` (the folder that contains `system/BBL`). The Windows and Linux default paths in the script are unverified guesses; on those systems expect to set the two variables.

Rules that hold for every command:
- Absolute paths for every file.
- One fresh `--outputdir` per slice, and `cd` into a work folder first: `--info` and `--help` write a `result.json` into the current directory.
- A plate slices in about a second for a small part. Nothing is sent to the printer.
- Slicing works while the Bambu Studio window is open.

Two names are used below. The **machine preset** includes the nozzle (`Bambu Lab A1 mini 0.4 nozzle`); `--load-settings` wants that one. The **printer model** does not (`Bambu Lab A1 mini`); `slice_check.py` wants that one. `find_presets.py` prints both.

## Recipe A: a bare model (STL) for your printer

A model file carries no settings. Studio's own preset files cannot be loaded as they are: each stores only its differences from a parent, and the machine preset pulls its start G-code from separate template files. `flatten_preset.py` resolves both into files the CLI accepts.

```bash
W=/abs/work; mkdir -p "$W/presets" "$W/out"; cd "$W"
MACHINE="Bambu Lab A1 mini 0.4 nozzle"; MODEL="Bambu Lab A1 mini"

python3 "$SK/flatten_preset.py" printer "$MACHINE" "$W/presets"
# writes the machine preset, its default process (0.20mm Standard) and default filament (Bambu PLA Basic),
# then prints the three paths and a ready-to-paste --load-settings / --load-filaments line

"$B" --slice 0 --arrange 1 --ensure-on-bed --check-preset \
  --curr-bed-type="Textured PEI Plate" \
  --load-settings "<machine path>;<process path>" \
  --load-filaments "<filament path>" \
  --outputdir "$W/out" /abs/model.stl > "$W/out/log.txt" 2>&1

python3 "$SK/slice_check.py" "$W/out" "$MODEL"
```

Another process or filament:

```bash
python3 "$SK/find_presets.py" "$MACHINE" PETG          # presets made for this machine, filtered by a substring
python3 "$SK/find_presets.py" "$MACHINE" 0.16          # the filter applies to process and filament names alike
python3 "$SK/flatten_preset.py" filament "Generic PETG @BBL A1M" "$W/presets"
python3 "$SK/flatten_preset.py" process  "0.16mm Optimal @BBL A1M" "$W/presets"
```

The owner's own calibrated filament presets are listed too and flatten the same way (a user preset derived from a system one sliced with `--check-preset` and passed the check). When several presets match what the owner said ("0.16 layers" matches both an Optimal and a High Quality process), pick one, name it in the answer, and offer the other: comparing them is one more slice.

- `--curr-bed-type` is required for a correct bed: without it the slice uses Cool Plate. Accepted names: `Cool Plate`, `Engineering Plate`, `High Temp Plate` (the smooth PEI plate), `Textured PEI Plate`, `Supertack Plate`. Any other spelling is −2. A plate the filament preset has no temperature for is refused (−61; PLA Basic on the Engineering Plate).
- `--check-preset` rejects a filament preset made for another printer (return code −5). Without it the slice succeeds with wrong numbers: on an A1 mini, the X1C variant of the same PLA gave 25m 57s instead of 30m 41s.
- A process preset made for another printer is always rejected (−17).
- Keep `--arrange 1`. With `--arrange 0` the object list is missing from `result.json` and the fit cannot be checked.
- Several model files can be given in one command; they land on one plate. For "two on one plate", give the same file twice. Printed separately, two copies cost twice the single total, heat-up included both times.
- Extra settings go into the same command as overrides, for example `--wall-loops=3` (see Overriding settings).
- Rotate and scale: `--rotate 90` (around Z), `--rotate-x`, `--rotate-y`, `--scale 1.5`. After `--rotate-x`/`--rotate-y` the part can end up half under the bed; `--ensure-on-bed` lifts it.
- A machine preset the owner copied and renamed in Studio was rejected with the stock process (−17). 2026-11-26, H2S only. Use the system machine preset.

## Recipe B: a 3MF project saved for your printer

The project carries its own settings.

```bash
mkdir -p /abs/out; cd /abs/work
"$B" --slice 0 --outputdir /abs/out /abs/project.3mf > /abs/out/log.txt 2>&1
python3 "$SK/slice_check.py" /abs/out "$MODEL"
```

`--slice 0` slices every plate, `--slice N` only plate N. For a batch of files, loop with a separate `--outputdir` per file.

Check first what the file is:

```bash
python3 "$SK/project_info.py" /abs/project.3mf
# printer model, machine and process presets, bed type, what the author changed,
# filament slots in order, and which slot each object is assigned to
```

A 3MF exported from CAD has no settings inside; the script says so, and the file is then a bare model (recipe A). A project saved for another printer model goes to recipe C.

## Recipe C: a 3MF made for another printer

A downloaded project is usually set up for the author's printer. Sliced as it is, the numbers are for that printer; `slice_check.py` fails it on the printer model. Load your own presets on top:

```bash
"$B" --slice 0 --arrange 1 --check-preset \
  --load-settings "<machine path>;<process path>" \
  --load-filaments "<filament path>;<filament path>;;<filament path>" \
  --outputdir /abs/out /abs/project.3mf > /abs/out/log.txt 2>&1
python3 "$SK/slice_check.py" /abs/out "$MODEL"
```

- `--arrange 1` is needed: otherwise objects keep their coordinates from the other bed and a smaller printer answers −50.
- `--load-filaments` is positional, one entry per filament slot of the project; `project_info.py` lists the slots. One entry replaces slot 1 only. An empty entry leaves that slot as it is: `";;;F;"` replaces slot 4. Match each slot's material: a PETG slot gets a PETG preset for your printer (`find_presets.py "<machine preset>" PETG`).
- A slot you did not replace keeps the other printer's filament preset, and the slice still succeeds. Measured on a five-slot project whose object used slot 4: 58m 9s with the foreign preset, 45m 2s with the right one. `--check-preset` does not see this case; `slice_check.py` does, and names the slot.
- Slots no object uses can stay as they are; the checker lists only slots that consumed filament.
- The bed type saved in the project is kept. If the owner's plate is different, add `--curr-bed-type`; either way read `curr_bed_type` in the checker's settings line.
- The loaded process does not wipe everything the author set. In the one GUI-saved project tried, a brim type the author had changed (listed under "settings the author changed" by `project_info.py`) was still applied after loading another printer's process; layer height, walls and infill came from the loaded process. Read the checker's settings line and tell the owner what was applied. Per-object settings inside the project were not examined.

## Supports, brim, orientation

- Stock processes have supports off. Whether a part needs them shows in `slicer warning: … floating cantilever` / `floating regions` in the checker output. The warning is only produced with supports off.
- A slice with tree supports from the bed only: `--enable-support --support-style=tree_organic --support-on-build-plate-only`.
- The cost of supports is the difference between two slices. The `support lines` figure counts only the support extrusion, not the extra travel.
- Brim defaults to `auto_brim`; on the two parts tried it built nothing. Explicit: `--brim-type=outer_only --brim-width=5`.
- `--orient 1` lets the slicer pick the orientation. On the sample T-bracket it re-oriented the part: the cantilever warning and the overhang walls went away, total time unchanged.
- `--arrange 1` may rotate a part around Z to make it fit; `--allow-rotations=0` forbids that. The checker prints the placed footprint; compare it with the `--info` size.

## Overriding settings

Any setting key with hyphens instead of underscores, value after `=`. Works for 3MF and model files and wins over presets and the project.

```bash
--wall-loops=3 --sparse-infill-density=30% --layer-height=0.12 --enable-support=0
```

A boolean is switched on bare (`--enable-support`) and off with `=0`. The form `--enable-support 1` breaks the run: `1` is read as an input file, return code −3.

Tried and confirmed in the G-code: `wall-loops`, `sparse-infill-density`, `layer-height`, `enable-support`, `support-style`, `support-on-build-plate-only`, `brim-type`, `brim-width`, `curr-bed-type`. For any other key, confirm it in the checker's settings line or with `grep "^; <key> = " plate_1.gcode`.

## What the output folder holds

| File | What to take from it |
|---|---|
| `result.json` | `return_code`, `error_string`; per plate in `sliced_plates[]`: `total_predication` (seconds, same as "total estimated time"), `filaments[].total_used_g` per slot `id`, `feature_type_times` (seconds per line type: `Support`, `Support interface`, `Brim`, `Travel`…), `objects[].bbox`, `warning_message` |
| `plate_N.gcode` | `HEADER_BLOCK`: times, layer count, weight, `max_z_height`. `CONFIG_BLOCK`: every applied setting as `; key = value` |
| `log.txt` | your redirect of stdout/stderr; the reason for a failed run |

- Quote "total estimated time" to the owner. It includes heat-up and the pre-print routine; "model printing time" does not. The gap was between 5 and 7.5 minutes on the eight printers sliced.
- `bbox` is the placed footprint after arrange, so it differs from the model when arrange rotated the part. The model's own size comes from `--info`. `bbox.x/y` is the minimum corner. For plate 2 and up the coordinates are project-wide: plates sit on a grid with a pitch of 1.2 bed sizes (2026-11-26, H2S only; the checker relies on it).
- `main_used_g` equals `total_used_g` even with supports; the support share in grams is not reported.
- `; total filament volume [cm^3]` in the G-code header is in mm³.
- `[error] Invalid T command (T65535).` in the log of a successful slice is noise.
- A failed run can still leave a `plate_1.gcode` behind. Trust `result.json`, not the presence of the file.

## How close to the GUI

One comparison, H2S, the sample T-bracket, same presets in both (0.20mm Standard, Bambu PLA Pure, Engineering Plate):

| | GUI | Command line |
|---|---|---|
| Total time | 34m 8s | 33m 52s |
| Model printing time | 28m 29s | 28m 12s |
| Filament | 2.76 m, 8.24 g | 2.78 m, 8.29 g |

Under 1% apart. The part sat in a different place on the bed in the two slices, which may be the whole difference; that was not isolated.

The same comparison showed how much the filament preset matters: on the H2S this part is 22m 38s with Bambu PLA Basic and 33m 52s with Bambu PLA Pure (their presets allow 25 and 12 mm³/s). Find out which filament is loaded before quoting a time; "some PLA" is not enough.

## Other commands

| Command | Result |
|---|---|
| `"$B" --info /abs/model.stl` (or `.3mf`) | `size_x/y/z` in mm, `manifold`, `number_of_parts`, `volume` in mm³, printed to stdout |
| `"$B" --export-stls /abs/dir /abs/project.3mf` | one STL per object |
| `"$B" --export-3mf /abs/out.3mf /abs/project.3mf` | re-save in the current Studio format (an absolute path works here, where there is no `--outputdir`) |
| `--slice 0 --export-3mf name.3mf --outputdir /abs/out …` | project with the slice inside. Give a bare file name: it is written into the output folder, and a path gets the folder prepended twice |
| `"$B" --export-settings /abs/s.json /abs/project.3mf` | flat dump of the project's settings. It does not load back through `--load-settings` (−5) |

## Return codes

On macOS the process exit code is 256 + `return_code`.

| return_code | Meaning |
|---|---|
| −2 | invalid parameters: a plate number above the plate count; also what `--repetitions` and `--export-png` returned |
| −3 | input file not found, including a boolean's value taken for a file |
| −5 | a preset file was not accepted: not parseable, or (with `--check-preset`) a filament made for another printer |
| −17 | the process preset is not compatible with the printer |
| −50 | no object lies fully inside the printable volume: too big, in an excluded bed corner, or left at another bed's coordinates |
| −52 | an object is over the bed boundary (seen when one of two model files did not fit the printer) |
| −61 | validation failed; `log.txt` says why (seen: the bed type does not support the filament) |

## Not verified

- Windows and Linux: paths, exit codes, everything.
- CLI numbers against the GUI's beyond the one comparison under "How close to the GUI". For A1, A1 mini and A2L the CLI caps acceleration (`cli_config.json` shipped with Studio; X/Y 6000 where the preset says 20000), so its time for those printers may be longer than the GUI shows.
- Whether a CLI run disturbs an open Studio session beyond coexisting with it.
- Two filaments on a two-nozzle printer; multi-colour models; `--load-filament-ids`.
- STEP and OBJ input.
- Whether a command-line override beats per-object settings stored in a 3MF.
- Whether a project written by `--slice … --export-3mf` opens cleanly in the GUI.
- `--export-png` and `--repetitions` returned −2 as tried; a working form was not found.
