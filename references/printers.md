# What differs between printers

Measured 2026-12-07 on Bambu Studio 02.08.02.60, macOS. Bed sizes are not listed here on purpose: they change with Studio updates. Read them from the installed preset:

```bash
python3 "$SK/find_presets.py" "Bambu Lab X1 Carbon 0.4 nozzle" zzz    # the filter hides the preset lists
# printer model, bed corners, height, and when present: bed_exclude_area, extruder_printable_area
```

## What was actually sliced

| Printer | Recipe A, sample part | Total time (no supports / tree supports) |
|---|---|---|
| A1 mini | PASS | 30m 41s / 41m 58s |
| X1 Carbon | PASS | 24m 23s / 34m 33s |
| H2D | PASS | 23m 1s / 33m 48s |
| P2S | PASS | 24m 7s / 34m 51s |
| H2S | PASS | 22m 38s / 32m 28s |
| P1S | PASS | 23m 21s / 33m 32s |
| X1E | PASS | 24m 34s / not run |
| A1 | PASS with Generic PETG, 0.16mm Optimal, 3 walls | 58m 46s / not run |

Same part, same nominal process (0.20mm Standard, Bambu PLA Basic) except the A1 row: 8.4 to 8.7 g without supports, 11.0 to 11.4 g with. On the first five, a slice without presets, a part left below the bed and an oversized part behaved the same way. Raw presets, a machine preset without its templates and a foreign filament preset were run on the A1 mini only.

A2L, H2C, H2D Pro, P1P, X1, X2D: presets were read and flatten cleanly, nothing was sliced. Treat a first slice for one of them as unproven until the checker says PASS and the settings line looks right.

## Time is not comparable across printers by guesswork

The same part differs by 8 minutes between the A1 mini and the H2S. Never scale one printer's time to another; slice for the printer in question.

For A1, A1 mini and A2L the command line caps acceleration (`cli_config.json` inside the Studio install: X/Y 6000, where the preset says 20000). The G-code of an A1 mini slice shows `machine_max_acceleration_x = 6000`. Whether the GUI applies the same cap was not checked, so for these three the CLI time may be longer than the GUI's.

## Excluded bed corner: X1, X1 Carbon, X1E, P1P, P1S

Their presets carry `bed_exclude_area`: 18×28 mm at the front left. On the X1 Carbon (256×256 bed) a 230×230 footprint slices, 236×250 and 250×250 are rejected with −50. The P2S has no excluded corner: 256×256 slices.

So on these five a part can be smaller than the bed and still not fit. The slicer says so (−50); the answer to the owner is "does not fit flat at this size", not a bed-size comparison.

## Two nozzles: H2D, H2D Pro, H2C, X2D

Their presets carry `extruder_printable_area`, one polygon per nozzle. On the H2D the bed is 350 wide, the left nozzle reaches X 0–325 and the right one X 25–350; heights are 320 and 325.

Measured on the H2D with a 50 mm wide bar and one filament:
- 300 mm long, rotation forbidden (`--allow-rotations=0`): slices.
- 306 mm, rotation forbidden: −50. The usable length is the stretch both nozzles reach, 300 mm, not the 350 mm bed.
- 324 mm with default arrange: slices with exit 0, but the bar is placed at 45° (footprint 264.5×264.5). The same bar on the single-nozzle H2S lies straight.

What to do with this:
- For a long part on a two-nozzle printer, compare the checker's "placed footprint" with the `--info` size. If they differ, tell the owner the part only fits diagonally.
- Do not promise a fit from `printable_area` alone.
- With one filament the slice came out with `filament_map = 1`. Which nozzle a second filament gets, and how the reach changes then, was not measured.
- H2D Pro, H2C and X2D have the same preset keys; none was sliced.

## Preset names do not follow one pattern

The default process and filament for a machine are written in its preset, and they are not guessable:

| Machine preset | Default process | Default filament |
|---|---|---|
| A1 mini 0.4 | 0.20mm Standard @BBL A1M | Bambu PLA Basic @BBL A1M |
| P1S 0.4 | 0.20mm Standard @BBL X1C | Bambu PLA Basic @BBL P1S 0.4 nozzle |
| X1E 0.4 | 0.20mm Standard @BBL X1C | Bambu PLA Basic @BBL X1C |
| H2D Pro 0.4 | 0.20mm Standard @BBL H2DP | Bambu PLA Basic @BBL H2DP |

`flatten_preset.py printer` reads the defaults for you; `find_presets.py "<machine preset>"` lists everything made for that machine.
