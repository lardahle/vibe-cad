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

## Prerequisites

- **Python 3.10+**
- **[uv](https://docs.astral.sh/uv/)** (the setup script installs it if
  missing)
- **[Claude Code](https://claude.com/claude-code)** or another AI coding agent
- **[OrcaSlicer](https://github.com/OrcaSlicer/OrcaSlicer/releases)** — for
  slicing (text-to-cad's `print3d` skill drives it)
- **[Bambu Connect](https://wiki.bambulab.com/en/software/bambu-connect)** —
  for sending prints to Bambu Lab printers (optional, Windows/macOS)

## Setup

```bash
git clone https://github.com/lardahle/vibe-cad.git
cd vibe-cad
./setup.sh
```

The setup script:
1. Installs `uv` if not present
2. Installs `text-to-cad` as a uv tool (the `cad` command)
3. Installs `build123d-mcp` in a local venv
4. Disables text-to-cad telemetry by default (set `DO_NOT_TRACK=0` to opt back
   in)
5. Optionally clones the NZ hardware design template as a reference

After setup, open Claude Code in this directory and describe a part:

> "Design a phone stand that holds a phone at 60 degrees, with a cable slot in
> the back. Make it print without supports."

## Workflow

1. **Describe** your part to Claude in plain language.
2. Claude writes a **build123d script** (parametric Python CAD).
3. The script exports **STL** or **3MF** to `models/output/`.
4. **Slice** in OrcaSlicer with your printer's presets.
5. **Print** via Bambu Connect or your printer's interface.

## Project layout

```
vibe-cad/
├── CLAUDE.md              # Agent instructions
├── setup.sh               # One-command install
├── models/                # Your models go here
│   └── output/            # Exported STL/3MF files
│       └── .gitkeep
├── pcba-ideas/            # Hardware ideas log
│   ├── README.md
│   └── LOG.md
├── reference/             # Optional reference material
│   └── nz-hardware-template/  # Git submodule (optional)
└── THIRD-PARTY-LICENSES.md
```

## PCBA ideas

If a project involves electronics (sensors, LEDs, motors, batteries,
microcontrollers), Claude logs a summary in `pcba-ideas/LOG.md`. Review the
log and tell the repo owner if anything could become a PCB assembly project.

## Telemetry

text-to-cad has telemetry enabled by default (anonymous usage data sent to
texttocad.dev). The setup script sets `DO_NOT_TRACK=1` to disable it. To
opt back in, unset that variable or run:

```bash
cad telemetry on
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
  — included as a git submodule; its license does not extend to the rest of
  this repo

See [THIRD-PARTY-LICENSES.md](THIRD-PARTY-LICENSES.md) for full details.
