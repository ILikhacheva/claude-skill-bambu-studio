# Bambu Studio CLI skill for Claude Code (unofficial)

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![Buy me a coffee](https://img.shields.io/badge/Buy%20me%20a%20coffee-%E2%98%95-FFDD00)](https://buymeacoffee.com/innalab)

![Claude Code slices a 3MF project with the skill and answers with time, grams and whether supports are needed](docs/demo.gif)

*A real run from our [coffee carafe handle video](https://www.youtube.com/watch?v=PJXzUqJB2f8), shortened and re-typeset: one 3MF project for a Bambu Lab H2S, sliced as it is, without supports and in two ASA presets.*

Claude slices your model with the Bambu Studio you already have installed, without opening its window, and tells you the print time, the grams, whether the part needs supports and whether it fits your printer. Every slice goes through an acceptance check first, because Bambu Studio's command line says "Success." for several kinds of wrong result.

Not affiliated with or endorsed by Bambu Lab. "Bambu Lab" and "Bambu Studio" are trademarks of their owner and are used here only to say what the skill works with.

## What you can ask

- How long will this STL or 3MF take on my printer, and how many grams per filament slot?
- Does it need supports, and what do they cost? (Claude slices twice and compares.)
- Does it fit? The answer comes from the slicer, not from the bed size on the box.
- Re-slice a 3MF someone made for their printer, for mine.
- Compare settings by numbers: 0.16 against 0.20 layers, two walls against three.

## What the check catches

Each of these ended with "Success." and exit code 0 when we ran it:

| What went wrong | What the numbers looked like |
|---|---|
| No presets given for a bare STL | sliced for a nameless 200×200 bed, 0 g |
| Bambu's preset files loaded as they are | 0 g, 1 h 4 min where 30 min is right |
| Printer preset without its start G-code templates | time 7 minutes short, weight still believable |
| Filament preset made for another printer | 25 min 57 s where 30 min 41 s is right |
| Downloaded 3MF re-sliced for your printer, one filament slot left over from the author's | 58 min where 45 min is right |
| Part left half under the bed after a rotation | time roughly halved |

The third row is where Claude lands without the skill. We gave it the job with no help: one small bracket, an A1 mini, Bambu PLA. It made 22 tool calls, worked out Bambu's preset inheritance by hand, cross-checked the weight and reported 23 min 29 s. With the printer's complete preset the same slicer says 30 min 41 s: the start routine lives in a separate template file, and nothing in the output said it was missing. That was one run, but it is the failure this skill exists for.

With the skill, Claude runs the check after every slice and gives you numbers only when it passes.

## Install

You need Claude Code, Python 3, and Bambu Studio installed and started at least once (the skill reads the printer, process and filament presets it installs).

As a plugin, in Claude Code:

```
/plugin marketplace add ILikhacheva/claude-skill-bambu-studio
/plugin install bambu-studio-cli@innalab
```

Or as a plain skill folder:

```bash
git clone https://github.com/ILikhacheva/claude-skill-bambu-studio.git ~/.claude/skills/bambu-studio-cli
```

Without git, download the ZIP from [Releases](https://github.com/ILikhacheva/claude-skill-bambu-studio/releases/latest) and move the `bambu-studio-cli` folder from it into `~/.claude/skills/`.

Start a new Claude Code session afterwards.

## Try it

Ask Claude:

> Slice the sample t-bracket.stl that comes with the Bambu Studio CLI skill for my Bambu Lab A1 mini, and tell me the time, the grams and whether it needs supports.

Use your own printer's name. You should get a time, about 8.4 g, a note that the part has a floating cantilever, and a mention that the check passed.

## Tested, and not tested

Tested on macOS with Bambu Studio 02.08.02.60, slicing for A1, A1 mini, P1S, P2S, X1 Carbon, X1E, H2D and H2S. In the one case we compared with the Bambu Studio window (H2S, same presets), time and grams were within 1%.

Not tested: Windows and Linux. The scripts take the install paths from two environment variables there (see `references/cli-reference.md`, Setup). The other Bambu printers (A2L, H2C, H2D Pro, P1P, X1, X2D) use the same presets and should work; we have not sliced for them. If you try one, an issue with the result is welcome.

## What it does not do

- It does not send anything to the printer or control it. You start prints from Bambu Studio.
- It does not replace looking at the preview before a long print.
- It ships no Bambu presets. They are read from your own Bambu Studio install.

## What is inside

- `SKILL.md`: the workflow Claude follows
- `scripts/`: preset finder, preset flattener, 3MF project inspector, slice acceptance check
- `references/`: command-line reference (flags that work and flags that don't, return codes, output fields), differences between printers, optional field notes from months of printing on an H2S
- `sample/t-bracket.stl`: a small test part with an overhang

Changes are listed in `CHANGELOG.md`.

## Made by InnaLab

[InnaLab](https://innalab.com/?utm_source=github&utm_medium=readme&utm_campaign=bambu-skill) is a 3D modelling and prototyping studio in Finland. We turn drawings into CAD models and print parts on a Bambu Lab H2S, and this skill is how we plan prints now. Our coffee carafe handle, for example: 4 h 01 min and 72.1 g of PETG with supports.

- Need a part modelled or printed: [innalab.com](https://innalab.com/?utm_source=github&utm_medium=readme&utm_campaign=bambu-skill)
- Free browser generators for a QR plate or sign and a lithophane, STL and 3MF: [design.innalab.com/tools](https://design.innalab.com/tools/?utm_source=github&utm_medium=readme&utm_campaign=bambu-skill)
- Videos about our prints: [YouTube @innalab.studio](https://www.youtube.com/@innalab.studio)
- Files for your own printer: [InnaLab on Etsy](https://www.etsy.com/shop/InnaLab)

## Licence

MIT, see [LICENSE](LICENSE).
