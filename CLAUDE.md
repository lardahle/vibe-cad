# vibe-cad — Claude Code project instructions

Help the user design 3D-printable parts by describing them in plain language.

## Tools available

- **text-to-cad** (`cad` command): the primary CAD tool. Use its `cad` skill
  for modeling, `print3d` skill for slicing and printing.
  Run `cad --version` at the start of a session. If missing, run `uv tool install cad`.
- **build123d-mcp**: interactive build123d MCP server for incremental building,
  measurement, validation and rendering. Use it for iterative design where you
  need to measure, compare and verify geometry step by step.
- **build123d-claude-plugin** (optional): a lighter build123d integration if
  build123d-mcp is not available.

### When to use which

- **Quick model from a description**: use text-to-cad's `cad` skill.
- **Iterative parametric design with measurement**: use build123d-mcp.
- **Slicing and printing**: see [Printers](#printers). Use PrusaSlicer for the
  Prusa printers, Bambu Studio for the X1 Carbon, and text-to-cad's `print3d`
  skill for the Bambu Lab H3C.

## Modeling conventions

- Every script starts with a named **parameter block** (`width = 40.0  # mm`).
  No magic numbers inside geometry calls.
- All dimensions in millimetres.
- Construction order: base solid, then secondary features (holes, ribs,
  pockets), then finishing (fillets, chamfers).
- Derive coordinates from parameters, not hand-computed positions.
- Orient parts print-side down (flat face on the build plate, bbox min Z near 0).
- Validate before exporting: `validate()` via build123d-mcp, or run the script
  and check that the mesh is watertight.

## Export

- Save models to `models/` and exports to `models/output/`.
- Default formats: STL (universal) and 3MF (preserves units and metadata).
- Check that the part fits the build volume of the printer it is for (below).

## Printers

| Printer | Build volume (X × Y × Z) | Slicer | Notes |
|---------|--------------------------|--------|-------|
| Prusa CORE One | 250 × 220 × 270 mm | PrusaSlicer | Enclosed. The CORE One L is a different, larger printer. |
| Prusa MK4 | 250 × 210 × 220 mm | PrusaSlicer | Open frame: an enclosure is recommended for ASA, ABS and PC. |
| Bambu Lab H3C | 330 × 320 × 325 mm | OrcaSlicer | 9-tool changer: multi-material prints if several filaments are loaded. |
| Bambu Lab X1 Carbon | 256 × 256 × 256 mm | Bambu Studio | Enclosed. The front-left 18 × 28 mm of the bed is reserved. Several filaments only with an AMS. |

- If the user has not said which printer a part is for, keep it within
  **250 × 210 × 220 mm**, which fits all of them. If it has to be larger, ask
  which printer they will use.
- If `CLAUDE.local.md` names a default printer, use that one instead.
- Assume one material on the Prusas unless the user says they have an MMU3.

### Slicing for a Prusa

Use the settings the user prints with. They either open the STL or 3MF in
PrusaSlicer and pick their presets there, or save those presets once with
**File > Export > Export Config** to `presets/` (gitignored), for example
`presets/mk4-petg.ini`. With that file you can slice from the command line:

```bash
prusa-slicer --load presets/mk4-petg.ini --export-gcode \
  --output models/output/part.gcode models/output/part.stl
```

On Windows the command is `prusa-slicer-console.exe`, in the PrusaSlicer install
folder.

- **Check the size first.** The command line can slice a part that is larger
  than the bed without an error. Compare `prusa-slicer --info part.stl` with
  the table.
- **Check the settings.** Prusa profiles write binary G-code, which `grep`
  cannot read. Slice a second copy with `--no-binary-gcode` and confirm the
  printer and material:

  ```bash
  grep -E '^; (printer_model|bed_shape|nozzle_diameter|filament_type|temperature|bed_temperature) =' check.gcode
  ```

- G-code is for one printer model only. Slice again to move a job between the
  MK4 and the CORE One.
- The user sends the file and starts the print, through Prusa Connect,
  PrusaLink or a USB drive. Never ask for API keys or passwords, and do not
  report a print as started.

### Printing on the X1 Carbon

Export a 3MF, check its size against the table, and open it in Bambu Studio.
The user picks their presets, slices and prints there. On Windows, if 3MF files
do not open in Bambu Studio, start it with the file:

```powershell
& "$env:ProgramFiles\Bambu Studio\bambu-studio.exe" (Resolve-Path models\output\part.3mf)
```

Never ask for access codes, and do not report a print as started.

## PCBA ideas

When the user describes a project that involves electronics (sensors, LEDs,
motors, batteries, microcontrollers), append a one-paragraph summary to
`pcba-ideas/LOG.md` with the date. Format:

```markdown
## YYYY-MM-DD — Short title

One paragraph describing the idea and what electronics are involved.
```

This is a log for the repo owner to review — do not promise design or
manufacturing services.

## Reference material

`reference/nz-hardware-template/` (optional, cloned during setup) has a
phase-gated hardware design template for KiCad-based projects. Link to it when
relevant but do not copy its GPL-3.0 / CC BY 4.0 content into this repo's
MIT-licensed files.

## What NOT to do

- Do not invent slicer presets or printer settings. Use the user's own, or
  open the model in PrusaSlicer or OrcaSlicer for them to choose.
- Do not copy GPL-licensed content from the NZ hardware template into
  MIT-licensed files.
- Do not include personal information in models or logs.
