<#
.SYNOPSIS
Export a prepared .blend file to a Roblox-friendly FBX with correct axes + embedded textures.

.DESCRIPTION
Calls Blender headless with export_accessory.py. Reads the .blend you've
edited (after prep-accessory.ps1 + manual rotation/attachment placement)
and writes an FBX with Roblox's expected axis convention (+Y up, -Z forward),
textures embedded in the FBX, and Empties preserved as attachments. The
output is the asset you import into Studio.

.PARAMETER InputPath
Path to the .blend file (typically pipelines/accessories/processed/<Type>/<name>/<name>.blend).

.PARAMETER Output
Optional output .fbx path. Defaults to the .blend's path with .fbx extension.

.EXAMPLE
.\tools\export-accessory.ps1 -InputPath pipelines/accessories/processed/Hat/viking/viking.blend
#>
[CmdletBinding()]
param(
    [Parameter(Mandatory)] [string] $InputPath,
    [string] $Output
)

$ErrorActionPreference = 'Stop'

$blenderExe = if ($env:BLENDER_EXE) { $env:BLENDER_EXE } else { 'C:\Program Files\Blender Foundation\Blender 5.1\blender.exe' }
if (-not (Test-Path $blenderExe)) {
    throw "Blender not found at $blenderExe. Set `$env:BLENDER_EXE to override."
}

$repoRoot = (Resolve-Path "$PSScriptRoot\..").Path
$pyScript = Join-Path $repoRoot 'tools\blender\export_accessory.py'
$inputAbs = (Resolve-Path $InputPath).Path

if (-not $Output) {
    $Output = [IO.Path]::ChangeExtension($inputAbs, '.fbx')
}

$blenderArgs = @('--background', '--python', $pyScript, '--', $inputAbs, $Output)

& $blenderExe @blenderArgs
if ($LASTEXITCODE -ne 0) { throw "Blender exited with code $LASTEXITCODE" }
Write-Host "OK: $Output"
