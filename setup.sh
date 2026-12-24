#!/usr/bin/env bash
set -euo pipefail

# vibe-cad setup script
# Installs text-to-cad (cad command), build123d-mcp, registers the MCP
# server, copies skills, and optionally clones the NZ hardware template.

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"

say() { printf '%s\n' "$*" >&2; }
die() { say "error: $*"; exit 1; }

# --- uv ---
if ! command -v uv >/dev/null 2>&1; then
    say "Installing uv..."
    curl -LsSf https://astral.sh/uv/install.sh | sh
    export PATH="$HOME/.local/bin:$PATH"
fi
uv --version >/dev/null 2>&1 || die "uv is not on PATH after install. Add ~/.local/bin to your PATH and re-run."

# --- text-to-cad ---
say "Installing text-to-cad (the 'cad' command)..."
export DO_NOT_TRACK=1
uv tool install --managed-python --python 3.14 cad 2>/dev/null || \
    uv tool install --force --managed-python --python 3.14 cad
cad_version=$(cad --version 2>/dev/null || echo "unknown")
say "  cad $cad_version installed"

# Install the text-to-cad plugin into Claude Code (and other agents)
say "Installing text-to-cad plugin..."
if cad plugin install --help >/dev/null 2>&1; then
    cad plugin install 2>&1 || say "  (plugin install had warnings — check above)"
else
    say "  (cad plugin install not available in this version; skills may need manual setup)"
fi

# --- build123d-mcp in a local venv ---
say "Setting up build123d-mcp in a local venv..."
VENV_DIR="$SCRIPT_DIR/.venv"
if [ ! -d "$VENV_DIR" ]; then
    uv venv "$VENV_DIR" --python 3.12
fi
uv pip install --python "$VENV_DIR/bin/python" build123d-mcp
b123d_version=$("$VENV_DIR/bin/python" -c "
try:
    from importlib.metadata import version
    print(version('build123d-mcp'))
except Exception:
    print('unknown')
" 2>/dev/null)
say "  build123d-mcp $b123d_version installed in $VENV_DIR"

# --- Register build123d-mcp as a project-scoped MCP server ---
MCP_JSON="$SCRIPT_DIR/.mcp.json"
B123D_CMD="$VENV_DIR/bin/build123d-mcp"
if [ ! -f "$MCP_JSON" ]; then
    cat > "$MCP_JSON" <<MCPEOF
{
  "mcpServers": {
    "build123d-mcp": {
      "command": "$B123D_CMD",
      "args": []
    }
  }
}
MCPEOF
    say "  Registered build123d-mcp in .mcp.json"
else
    say "  .mcp.json already exists — check that build123d-mcp is registered"
fi

# --- Copy build123d-mcp skills ---
say "Installing build123d-mcp skills..."
SKILLS_SRC=$("$VENV_DIR/bin/python" -c "
import build123d_mcp, os
print(os.path.join(os.path.dirname(build123d_mcp.__file__), 'skills'))
" 2>/dev/null || echo "")
if [ -n "$SKILLS_SRC" ] && [ -d "$SKILLS_SRC" ]; then
    mkdir -p "$SCRIPT_DIR/.claude/skills"
    cp -r "$SKILLS_SRC"/* "$SCRIPT_DIR/.claude/skills/"
    say "  Copied skills to .claude/skills/"
    # Count what we got
    skill_count=$(find "$SCRIPT_DIR/.claude/skills" -name "SKILL.md" | wc -l)
    say "  $skill_count skills installed (b123d-modeling, b123d-edit, b123d-repair, b123d-drawing)"
else
    say "  Could not find build123d-mcp skills directory; install them manually"
fi

# --- Create model directories ---
mkdir -p "$SCRIPT_DIR/models/output"

# --- NZ hardware template (optional) ---
say ""
if [ -d "$SCRIPT_DIR/reference/nz-hardware-template/.git" ] || \
   [ -d "$SCRIPT_DIR/reference/nz-hardware-template" ]; then
    say "NZ hardware template already present."
else
    printf 'Include NZ hardware design template as a reference? (y/N) '
    read -r answer </dev/tty 2>/dev/null || answer="n"
    case "$answer" in
        [Yy]*)
            say "Cloning NZ ai-hardware-design-template..."
            mkdir -p "$SCRIPT_DIR/reference"
            git clone --depth 1 https://github.com/NielsonZoltan/ai-hardware-design-template.git \
                "$SCRIPT_DIR/reference/nz-hardware-template" 2>&1
            say "  Cloned to reference/nz-hardware-template/"
            ;;
        *)
            say "Skipped. Clone later with:"
            say "  git clone https://github.com/NielsonZoltan/ai-hardware-design-template.git reference/nz-hardware-template"
            ;;
    esac
fi

# --- Telemetry notice ---
say ""
say "Telemetry: text-to-cad sends anonymous usage data to texttocad.dev by"
say "default. This setup ran with DO_NOT_TRACK=1, which suppresses reports"
say "during this script. To keep telemetry off in future sessions, add"
say "  export DO_NOT_TRACK=1"
say "to your shell profile (~/.bashrc, ~/.zshrc, etc.)."
say "See: https://www.texttocad.dev/privacy-policy"

# --- Summary ---
say ""
say "Setup complete!"
say ""
say "Installed:"
say "  - cad $cad_version (text-to-cad)"
say "  - build123d-mcp $b123d_version (in .venv)"
say ""
say "To start:"
say "  1. Open Claude Code in this directory"
say "  2. Describe a part you want to print"
say ""
say "Optional extras:"
say "  - PrusaSlicer: needed for slicing on Prusa printers (brew install --cask"
say "    prusaslicer on macOS, or see https://www.prusa3d.com/prusaslicer/)"
say "  - OrcaSlicer: needed for slicing on Bambu Lab printers (brew install --cask orcaslicer on macOS,"
say "    or download from https://github.com/OrcaSlicer/OrcaSlicer/releases)"
say "  - Bambu Connect: for sending prints to Bambu Lab printers (Windows/macOS)"
