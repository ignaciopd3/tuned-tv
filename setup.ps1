# Prepara un Windows nuevo: uv (que trae Python) y lo que pida la tele. Sin permisos de administrador.
#   powershell -ExecutionPolicy Bypass -File setup.ps1 [--for android|fire_os]
$ErrorActionPreference = 'Stop'
Set-Location $PSScriptRoot
$uv = (Get-Command uv -ErrorAction SilentlyContinue).Source
if (-not $uv) {
    $uv = Join-Path $HOME '.local\bin\uv.exe'
    if (-not (Test-Path $uv)) {
        powershell -NoProfile -ExecutionPolicy Bypass -Command 'irm https://astral.sh/uv/install.ps1 | iex'
    }
    $env:Path = (Split-Path $uv) + ';' + $env:Path
}
# Dentro de la app de Claude, AppData es una copia privada y uv no puede enlazar ahí el Python que descarga.
if (-not $env:UV_PYTHON_INSTALL_DIR) { $env:UV_PYTHON_INSTALL_DIR = Join-Path $HOME '.tv-opt\tools\python' }
& $uv sync --quiet
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
& $uv run run.py setup @args
exit $LASTEXITCODE
