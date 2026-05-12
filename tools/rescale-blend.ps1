<#
.SYNOPSIS
Scale all objects in a .blend file by a uniform factor and save in place.

.DESCRIPTION
Calls Blender headless with rescale_blend.py. Scales every object's location
and scale by the given factor (pivot at world origin), then bakes the scale
into mesh data. Mesh + attachment Empties stay anchored to each other.

.PARAMETER InputPath
Path to the .blend file to rescale.

.PARAMETER Factor
Uniform scale factor. 1.5 enlarges by 50%, 0.5 halves, etc.

.EXAMPLE
.\tools\rescale-blend.ps1 -InputPath pipelines\accessories\processed\Hat\wizard-hat-01\wizard-hat-01.blend -Factor 1.5
#>
[CmdletBinding()]
param(
    [Parameter(Mandatory)] [string] $InputPath,
    [Parameter(Mandatory)] [double] $Factor
)

$ErrorActionPreference = 'Stop'

$blenderExe = if ($env:BLENDER_EXE) { $env:BLENDER_EXE } else { 'C:\Program Files\Blender Foundation\Blender 5.1\blender.exe' }
if (-not (Test-Path $blenderExe)) {
    throw "Blender not found at $blenderExe. Set `$env:BLENDER_EXE to override."
}

$repoRoot = (Resolve-Path "$PSScriptRoot\..").Path
$pyScript = Join-Path $repoRoot 'tools\blender\rescale_blend.py'
$inputAbs = (Resolve-Path $InputPath).Path

& $blenderExe --background --python $pyScript -- $inputAbs "$Factor"
if ($LASTEXITCODE -ne 0) { throw "Blender exited with code $LASTEXITCODE" }
Write-Host "OK: rescaled $inputAbs by $Factor"
