#!/usr/bin/env bash
set -euo pipefail

# vibe-cad setup script
# Installs text-to-cad (cad command), build123d-mcp, and optionally
# the NZ hardware design template.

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
uv tool install cad 2>/dev/null || uv tool install --force cad
cad_version=$(cad --version 2>/dev/null || echo "unknown")
say "  cad $cad_version installed (telemetry disabled via DO_NOT_TRACK=1)"

# --- build123d-mcp in a local venv ---
say "Setting up build123d-mcp in a local venv..."
VENV_DIR="$SCRIPT_DIR/.venv"
if [ ! -d "$VENV_DIR" ]; then
    uv venv "$VENV_DIR" --python 3.12
fi
"$VENV_DIR/bin/pip" install --quiet build123d-mcp 2>/dev/null || \
    "$VENV_DIR/bin/pip" install build123d-mcp
b123d_version=$("$VENV_DIR/bin/python" -c "import build123d_mcp; print(build123d_mcp.__version__)" 2>/dev/null || echo "unknown")
say "  build123d-mcp $b123d_version installed in $VENV_DIR"

# --- Create model directories ---
mkdir -p "$SCRIPT_DIR/models/output"
touch "$SCRIPT_DIR/models/output/.gitkeep"

# --- NZ hardware template (optional) ---
if [ -f "$SCRIPT_DIR/.gitmodules" ] && grep -q "nz-hardware-template" "$SCRIPT_DIR/.gitmodules" 2>/dev/null; then
    say "NZ hardware template submodule already configured."
else
    printf '\nInclude NZ hardware design template as a reference? (y/N) '
    read -r answer </dev/tty 2>/dev/null || answer="n"
    case "$answer" in
        [Yy]*)
            say "Adding NZ ai-hardware-design-template as a submodule..."
            cd "$SCRIPT_DIR"
            git submodule add https://github.com/NielsonZoltan/ai-hardware-design-template.git reference/nz-hardware-template 2>/dev/null || \
                say "  (submodule already exists)"
            git submodule update --init --recursive reference/nz-hardware-template 2>/dev/null || true
            say "  Added at reference/nz-hardware-template/"
            ;;
        *)
            say "  Skipped. Run later with:"
            say "    git submodule add https://github.com/NielsonZoltan/ai-hardware-design-template.git reference/nz-hardware-template"
            ;;
    esac
fi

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
say "Telemetry is OFF by default (DO_NOT_TRACK=1)."
say "To opt in: unset DO_NOT_TRACK, or run: cad telemetry on"
say ""
say "Optional extras:"
say "  - OrcaSlicer: needed for slicing (brew install --cask orcaslicer on macOS)"
say "  - Bambu Connect: needed to send prints to Bambu Lab printers"
say "  - build123d-claude-plugin: pip install in .venv if you want the lighter plugin too"
