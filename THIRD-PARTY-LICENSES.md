# Third-party licenses

This project collates and references work under the following licenses.
Each component retains its original license.

## text-to-cad

- **What**: AI CAD agent — 3D modeling, slicing, printing, FEA, PCB, drawings
- **Author**: Thompson Labs LLC (earthtojake)
- **License**: MIT
- **Source**: https://github.com/earthtojake/text-to-cad
- **Installed via**: `uv tool install cad`

## build123d

- **What**: Python CAD library on the OpenCASCADE kernel
- **Author**: Roger Maitland (gumyr)
- **License**: Apache-2.0
- **Source**: https://github.com/gumyr/build123d

## build123d-mcp

- **What**: MCP server wrapping build123d for interactive 3D CAD
- **Author**: Paul Fremantle (pzfreo)
- **License**: Apache-2.0
- **Source**: https://github.com/pzfreo/build123d-mcp
- **Installed via**: `pip install build123d-mcp`

## build123d-claude-plugin (optional)

- **What**: Lightweight build123d Claude Code plugin
- **Author**: fingerskier
- **License**: MIT
- **Source**: https://github.com/fingerskier/build123d-claude-plugin
- **Last updated**: June 2026

## NielsonZoltan/ai-hardware-design-template (optional git submodule)

- **What**: Phase-gated hardware design template with KiCad integration
- **Author**: Nielson Zoltan LLC
- **License**: GPL-3.0-or-later (code), CC BY 4.0 (documentation)
- **Source**: https://github.com/NielsonZoltan/ai-hardware-design-template
- **Included as**: Git submodule at `reference/nz-hardware-template/`
- **Note**: The GPL-3.0 license applies only to the submodule's contents.
  It does not extend to the rest of this repository, which is MIT-licensed.
  Do not copy GPL-3.0-licensed code from the submodule into MIT-licensed files.
