<#
.SYNOPSIS
  Sets up vibe-cad on Windows. Safe to run again.
.DESCRIPTION
  Installs uv, text-to-cad (the 'cad' command) and build123d-mcp, adds the CAD
  skills to this folder, and builds a small test part. Offers to install Claude
  Code if it is missing. Does not need administrator rights.
.PARAMETER Printer
  Make one printer the default for this copy. Uses printers\<name>.md, for
  example -Printer X1C. Without it, the defaults in CLAUDE.md apply.
.PARAMETER SkipClaude
  Do not offer to install Claude Code.
.PARAMETER SkipShell
  Do not change PATH or add a desktop shortcut.
#>
param(
    [string]$Printer = '',
    [switch]$SkipClaude,
    [switch]$SkipShell
)

# Keep this file ASCII and compatible with Windows PowerShell 5.1.
Set-StrictMode -Version 2.0
$ErrorActionPreference = 'Stop'
$ProgressPreference = 'SilentlyContinue'
[Net.ServicePointManager]::SecurityProtocol = [Net.ServicePointManager]::SecurityProtocol -bor [Net.SecurityProtocolType]::Tls12

$Root = $PSScriptRoot
$Skills = Join-Path (Join-Path $Root '.claude') 'skills'
$TextToCadSkills = @('cad', 'engineering-drawing', 'print3d', 'render')
$env:DO_NOT_TRACK = '1'

function Say([string]$Text) { Write-Host $Text }
function Step([string]$Text) { Write-Host ''; Write-Host "== $Text" -ForegroundColor Cyan }

function Invoke-Tool([string]$What, [scriptblock]$Command) {
    & $Command
    if ($LASTEXITCODE -ne 0) { throw "$What failed (exit code $LASTEXITCODE)." }
}

function Add-ToSessionPath([string]$Dir) {
    if ($Dir -and (($env:PATH -split ';') -notcontains $Dir)) { $env:PATH = "$Dir;$env:PATH" }
}

function Write-TextFile([string]$Path, [string]$Text) {
    # Without a byte order mark, which some JSON readers reject.
    [IO.File]::WriteAllText($Path, $Text, (New-Object Text.UTF8Encoding($false)))
}

function Find-Command([string]$Name) {
    $found = Get-Command $Name -CommandType Application -ErrorAction SilentlyContinue | Select-Object -First 1
    if ($found) { return $found.Source }
    return $null
}

function Install-Uv {
    Step 'uv (installs the Python tools)'
    if ($env:UV_INSTALL_DIR) { Add-ToSessionPath $env:UV_INSTALL_DIR }
    Add-ToSessionPath (Join-Path $env:USERPROFILE '.local\bin')
    if (-not (Find-Command 'uv')) {
        # The official installer: https://docs.astral.sh/uv/getting-started/installation/
        Invoke-Tool 'Installing uv' {
            powershell.exe -NoProfile -ExecutionPolicy Bypass -Command 'irm https://astral.sh/uv/install.ps1 | iex'
        }
    }
    if (-not (Find-Command 'uv')) { throw 'uv was installed but cannot be found. Close this window and run setup again.' }
    Invoke-Tool 'uv' { uv --version }
}

function Install-Cad {
    Step 'text-to-cad (the cad command)'
    Invoke-Tool 'Installing text-to-cad' { uv tool install --managed-python --python 3.14 cad }
    Add-ToSessionPath ((uv tool dir --bin | Out-String).Trim())
    if (-not (Find-Command 'cad')) { throw 'cad was installed but cannot be found. Close this window and run setup again.' }
    Invoke-Tool 'cad' { cad --version }
    Invoke-Tool 'Turning off cad telemetry' { cad telemetry off }
    if (-not $SkipShell) { Invoke-Tool 'Adding cad to PATH' { uv tool update-shell } }
}

function Install-Build123dMcp {
    Step 'build123d-mcp (measuring and checking parts)'
    $python = Join-Path $Root '.venv\Scripts\python.exe'
    if (-not (Test-Path -LiteralPath $python)) {
        Invoke-Tool 'Creating the Python environment' { uv venv (Join-Path $Root '.venv') --managed-python --python 3.12 }
    }
    Invoke-Tool 'Installing build123d-mcp' { uv pip install --python $python build123d-mcp }

    # Register it for this folder, and keep any other servers already listed.
    $path = Join-Path $Root '.mcp.json'
    $config = $null
    if (Test-Path -LiteralPath $path) { $config = Get-Content -Raw -LiteralPath $path | ConvertFrom-Json }
    if (-not $config) { $config = New-Object PSObject }
    if (-not $config.PSObject.Properties['mcpServers']) {
        $config | Add-Member -NotePropertyName 'mcpServers' -NotePropertyValue (New-Object PSObject)
    }
    $server = New-Object PSObject -Property @{ command = (Join-Path $Root '.venv\Scripts\build123d-mcp.exe'); args = @() }
    $config.mcpServers | Add-Member -NotePropertyName 'build123d-mcp' -NotePropertyValue $server -Force
    Write-TextFile $path ($config | ConvertTo-Json -Depth 20)

    $source = (& $python -c 'import build123d_mcp, os; print(os.path.join(os.path.dirname(build123d_mcp.__file__), ''skills''))' | Out-String).Trim()
    if (-not $source -or -not (Test-Path -LiteralPath $source)) { throw 'The build123d-mcp skills were not found.' }
    New-Item -ItemType Directory -Force -Path $Skills | Out-Null
    Get-ChildItem -LiteralPath $source -Directory | Copy-Item -Destination $Skills -Recurse -Force
}

function Install-TextToCadSkills {
    Step 'text-to-cad skills'
    # In this folder only, so other Claude Code projects are not affected.
    $version = [regex]::Match((cad --version | Out-String), '\d+\.\d+\.\d+').Value
    if (-not $version) { throw 'Could not read the cad version.' }
    $zip = Join-Path ([IO.Path]::GetTempPath()) ("text-to-cad-" + [guid]::NewGuid().ToString('N') + '.zip')
    try {
        Invoke-WebRequest -UseBasicParsing -OutFile $zip -Uri "https://codeload.github.com/earthtojake/text-to-cad/zip/refs/tags/v$version"
        Add-Type -AssemblyName System.IO.Compression.FileSystem
        $archive = [IO.Compression.ZipFile]::OpenRead($zip)
        try {
            foreach ($skill in $TextToCadSkills) {
                $prefix = "text-to-cad-$version/skills/$skill/"
                $entries = @($archive.Entries | Where-Object { $_.FullName.StartsWith($prefix) -and $_.Name -and -not $_.FullName.Contains('..') })
                if ($entries.Count -eq 0) { throw "The $skill skill is not in text-to-cad $version." }
                foreach ($entry in $entries) {
                    $target = Join-Path (Join-Path $Skills $skill) $entry.FullName.Substring($prefix.Length)
                    New-Item -ItemType Directory -Force -Path (Split-Path -Parent $target) | Out-Null
                    [IO.Compression.ZipFileExtensions]::ExtractToFile($entry, $target, $true)
                }
            }
        } finally { $archive.Dispose() }
    } finally { Remove-Item -LiteralPath $zip -Force -ErrorAction SilentlyContinue }
    Say "Added: $($TextToCadSkills -join ', ')"
}

function Set-DefaultPrinter {
    $local = Join-Path $Root 'CLAUDE.local.md'
    if (-not $Printer) { return }
    Step "Default printer: $Printer"
    $source = Join-Path $Root ("printers\" + $Printer.ToLowerInvariant() + '.md')
    if (Test-Path -LiteralPath $local) {
        Say 'CLAUDE.local.md already exists, so it was left alone.'
    } else {
        Copy-Item -LiteralPath $source -Destination $local
        Say 'Saved in CLAUDE.local.md. Edit that file to change it.'
    }
}

function Test-Setup {
    Step 'Building a test part (the first run can take a few minutes)'
    $output = Join-Path $Root 'models\output'
    New-Item -ItemType Directory -Force -Path $output | Out-Null
    $part = Join-Path $output 'setup-test.stl'
    Remove-Item -LiteralPath $part -Force -ErrorAction SilentlyContinue
    $env:VIBECAD_TEST_PART = $part
    & (Join-Path $Root '.venv\Scripts\python.exe') -c 'import os; from build123d import Box, export_stl; export_stl(Box(20, 20, 10), os.environ[''VIBECAD_TEST_PART''])'
    if ($LASTEXITCODE -ne 0 -or -not (Test-Path -LiteralPath $part)) {
        throw ('The CAD engine could not build a test part. If the error above mentions a DLL, install ' +
            'https://aka.ms/vs/17/release/vc_redist.x64.exe and run setup again.')
    }
    Say 'Built models\output\setup-test.stl'
}

function Build-Example {
    Step 'Building the example cable clip (downloads the rest of the CAD engine once)'
    # Not fatal: cad fetches what is missing the next time it is used.
    $status = (cad server status | Out-String)
    $wasRunning = ($LASTEXITCODE -eq 0) -and ($status -match 'engine server')
    try {
        Invoke-Tool 'Starting the cad server' { cad server start }
        $built = (cad run (Join-Path $Root 'models\cable_clip.py') | Out-String)
        Say $built.Trim()
        $id = [regex]::Match($built, 'id: ([0-9a-f-]{36})').Groups[1].Value
        if (-not $id) { throw 'The example did not build.' }
        Invoke-Tool 'Exporting the example' { cad model export $id (Join-Path $Root 'models\output\cable-clip.3mf') }
    } catch {
        Write-Warning "$($_.Exception.Message) Setup continues. Claude can sort this out later."
    } finally {
        if (-not $wasRunning) { cad server stop }
    }
}

function Install-ClaudeCode {
    if ($SkipClaude) { return }
    Step 'Claude Code'
    if (Find-Command 'claude') { Say 'Already installed.'; return }
    Say 'Claude Code is what you talk to. It needs a paid Claude plan (or a Claude Console account).'
    $answer = Read-Host 'Install it now? (Y/n)'
    if ($answer -match '^\s*[Nn]') {
        Say 'Skipped. You can use the Code tab in the Claude desktop app instead: https://claude.com/download'
        return
    }
    # The official installer: https://code.claude.com/docs/en/setup
    Invoke-Tool 'Installing Claude Code' {
        powershell.exe -NoProfile -ExecutionPolicy Bypass -Command 'irm https://claude.ai/install.ps1 | iex'
    }
}

function Add-DesktopShortcut {
    $claude = Find-Command 'claude'
    if ($SkipShell -or -not $claude) { return $false }
    $shell = New-Object -ComObject WScript.Shell
    $shortcut = $shell.CreateShortcut((Join-Path ([Environment]::GetFolderPath('Desktop')) 'vibe-cad.lnk'))
    $shortcut.TargetPath = $env:ComSpec
    $shortcut.Arguments = "/k `"`"$claude`"`""
    $shortcut.WorkingDirectory = $Root
    $shortcut.Description = 'Design 3D-printable parts with Claude'
    if ($claude -like '*.exe') { $shortcut.IconLocation = "$claude,0" }
    $shortcut.Save()
    return $true
}

try {
    if ($env:OS -ne 'Windows_NT') { throw 'This script is for Windows. On macOS and Linux, run ./setup.sh.' }
    if ($Printer -and -not (Test-Path -LiteralPath (Join-Path $Root "printers\$($Printer.ToLowerInvariant()).md"))) {
        throw "There is no printers\$($Printer.ToLowerInvariant()).md. Leave out -Printer to use the defaults."
    }
    Say "Setting up vibe-cad in $Root"
    if ($Root -like '*OneDrive*') { Say 'Note: this folder is in OneDrive, which will sync 1 to 2 GB of tools. A folder outside OneDrive works better.' }
    Install-Uv
    Install-Cad
    Install-Build123dMcp
    Install-TextToCadSkills
    Set-DefaultPrinter
    Test-Setup
    Build-Example
    Install-ClaudeCode
    $hasShortcut = Add-DesktopShortcut

    Write-Host ''
    Write-Host 'vibe-cad is ready.' -ForegroundColor Green
    if ($hasShortcut) {
        Say 'Open "vibe-cad" on your desktop, sign in if asked, and describe a part.'
    } else {
        Say "Open Claude Code in $Root and describe a part."
    }
    exit 0
} catch {
    Write-Host ''
    Write-Host "Setup stopped: $($_.Exception.Message)" -ForegroundColor Red
    Write-Host 'It is safe to run setup again.'
    exit 1
}
