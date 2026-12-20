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
- **Slicing and printing**: use text-to-cad's `print3d` skill.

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
- Build volume: **330 × 320 × 325 mm** (Bambu Lab H3C). The H3C has a 9-tool
  changer — multi-material prints are available if the user has loaded multiple
  filaments.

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

- Do not invent OrcaSlicer presets or printer settings. Use the user's own, or
  open the model in OrcaSlicer for them to choose.
- Do not copy GPL-licensed content from the NZ hardware template into
  MIT-licensed files.
- Do not include personal information in models or logs.
