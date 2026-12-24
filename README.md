# vibe-cad

Describe a 3D-printable part to Claude (or another AI coding agent) and get a
printer-ready file. This repo collates the best open-source tools for
AI-assisted CAD and 3D printing into one setup, with extras for parametric
hardware design.

## What's included

| Tool | What it does | License |
|------|-------------|---------|
| [text-to-cad](https://github.com/earthtojake/text-to-cad) | Full CAD agent: build123d models, OrcaSlicer slicing, Bambu Lab printing, FEA, engineering drawings, PCB design | MIT (Thompson Labs LLC) |
| [build123d-mcp](https://github.com/pzfreo/build123d-mcp) | Interactive build123d MCP server with measurement, validation, rendering and repair skills | Apache-2.0 (Paul Fremantle) |
| [build123d-claude-plugin](https://github.com/fingerskier/build123d-claude-plugin) | Lightweight build123d Claude plugin with 7 tools (optional) | MIT |
| [NZ ai-hardware-design-template](https://github.com/NielsonZoltan/ai-hardware-design-template) | Phase-gated hardware design template with KiCad (reference, optional) | GPL-3.0-or-later / CC BY 4.0 (Nielson Zoltan LLC) |

### Not included

- **hunter-stradley/bambustudio-mcp** — the repo is no longer available on
  GitHub (404 as of Dec 2026). text-to-cad's `print3d` skill covers Bambu Lab
  printer integration via OrcaSlicer and Bambu Connect.
- **synman/bambu-mcp** — full Bambu printer control over MQTT, but has no
  license file. Can't redistribute or recommend without one.
- **DennisSiersma/bambu-mcp** — MIT, macOS-only Bambu Studio CLI wrapper
  (slice, preview, open in app). Worth checking if you're on macOS and want
  tighter Bambu Studio integration.

## Supported platforms

- **macOS** and **Linux** (the setup script is bash).
- **Windows** 10 and 11, 64-bit (`setup.cmd`, no administrator rights needed).

## Supported printers

| Printer | Build volume | Slice with | Send with |
|---------|--------------|------------|-----------|
| Prusa CORE One | 250 × 220 × 270 mm | PrusaSlicer | Prusa Connect, PrusaLink or USB drive |
| Prusa MK4 | 250 × 210 × 220 mm | PrusaSlicer | Prusa Connect, PrusaLink or USB drive |
| Bambu Lab H3C | 330 × 320 × 325 mm | OrcaSlicer | Bambu Connect |
| Bambu Lab X1 Carbon | 256 × 256 × 256 mm | Bambu Studio | Bambu Studio |

Tell Claude which one a part is for. If you don't, it keeps the part small
enough to fit all of them. To use another printer, add it to the table in
`CLAUDE.md`.

To make one printer the default for your copy, put your instructions in
`CLAUDE.local.md` (not committed). `printers/x1c.md` is a ready-made one for the
X1 Carbon.

## Prerequisites

- **[Claude Code](https://claude.com/claude-code)** or another AI coding agent
- **[uv](https://docs.astral.sh/uv/)** (the setup script installs it if
  missing)
- **[PrusaSlicer](https://www.prusa3d.com/prusaslicer/)** — for slicing on
  Prusa printers. Add your printer in the Configuration Wizard.
- **[OrcaSlicer](https://github.com/OrcaSlicer/OrcaSlicer/releases)** — for
  slicing on the H3C (text-to-cad's `print3d` skill drives it)
- **[Bambu Studio](https://bambulab.com/en/download/studio)** — for slicing and
  printing on the X1 Carbon
- **[Bambu Connect](https://wiki.bambulab.com/en/software/bambu-connect)** —
  for sending prints to Bambu Lab printers (optional, Windows/macOS)

## Setup

```bash
git clone https://github.com/lardahle/vibe-cad.git
cd vibe-cad
./setup.sh
```

On Windows, [download the zip](https://github.com/lardahle/vibe-cad/archive/refs/heads/main.zip),
extract it to a folder outside OneDrive, and double-click `setup.cmd`. For an
X1 Carbon as the default printer, run `.\setup.cmd -Printer X1C` in that folder
instead. The Windows script does steps 1 to 4 below, but adds the text-to-cad
skills to this folder only. It also builds an example part, offers to install Claude
Code, and adds a desktop shortcut.

The setup script:
1. Installs `uv` if not present
2. Installs `text-to-cad` as a uv tool (the `cad` command) and its Claude Code plugin
3. Installs `build123d-mcp` in a local venv and registers it as a project MCP server
4. Copies build123d skills (modeling, editing, repair, drawing) into `.claude/skills/`
5. Optionally clones the NZ hardware design template as a reference

After setup, open Claude Code in this directory and describe a part:

> "Design a phone stand that holds a phone at 60 degrees, with a cable slot in
> the back. Make it print without supports."

## Workflow

1. **Describe** your part to Claude in plain language.
2. Claude writes a **build123d script** (parametric Python CAD).
3. The script exports **STL** or **3MF** to `models/output/`.
4. **Slice** with your printer's presets, in PrusaSlicer (Prusa) or OrcaSlicer
   (Bambu Lab).
5. **Print** via Prusa Connect, Bambu Connect or your printer's interface.

## Project layout

```
vibe-cad/
├── CLAUDE.md              # Agent instructions
├── setup.sh               # One-command install (macOS, Linux)
├── setup.cmd, setup.ps1   # The same for Windows
├── printers/              # Ready-made default-printer instructions
├── models/                # Your models go here
│   └── output/            # Exported STL/3MF files
│       └── .gitkeep
├── presets/               # Your exported slicer settings (optional, not committed)
├── pcba-ideas/            # Hardware ideas log
│   ├── README.md
│   └── LOG.md
├── reference/             # Optional reference material
│   └── nz-hardware-template/  # Cloned on setup (optional)
├── .mcp.json              # MCP server registration (generated by setup)
├── .claude/skills/        # build123d skills (copied by setup)
├── CONTRIBUTING.md        # How to contribute
└── THIRD-PARTY-LICENSES.md
```

## PCBA ideas

If a project involves electronics (sensors, LEDs, motors, batteries,
microcontrollers), Claude logs a summary in `pcba-ideas/LOG.md`. Review the
log and tell the repo owner if anything could become a PCB assembly project.

## Telemetry

text-to-cad sends anonymous usage data to texttocad.dev by default. The setup
script suppresses it during install (`DO_NOT_TRACK=1`). To keep telemetry off
in future sessions, add this to your shell profile (`~/.bashrc`, `~/.zshrc`):

```bash
export DO_NOT_TRACK=1
```

See text-to-cad's [privacy policy](https://www.texttocad.dev/privacy-policy)
for details.

## Licenses

This repo's own code (setup script, CLAUDE.md, glue) is **MIT**.

Each included tool keeps its own license:
- text-to-cad: MIT (Thompson Labs LLC)
- build123d-mcp: Apache-2.0 (Paul Fremantle)
- build123d: Apache-2.0 (Roger Maitland)
- build123d-claude-plugin: MIT (fingerskier)
- NZ ai-hardware-design-template: GPL-3.0-or-later (code) / CC BY 4.0 (docs)
  — cloned as an optional reference; its license does not extend to the rest of
  this repo

See [THIRD-PARTY-LICENSES.md](THIRD-PARTY-LICENSES.md) for full details.
