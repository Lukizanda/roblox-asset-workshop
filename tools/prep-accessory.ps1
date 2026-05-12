<#
.SYNOPSIS
Prep a Meshy FBX into a .blend file ready for manual rotation + attachment placement.

.DESCRIPTION
Calls Blender headless with prep_accessory.py. Strips Meshy's broken skin
bindings, scales per accessory type, adds a named attachment Empty at the
origin, saves a .blend you can open and tweak by hand. Open the resulting
.blend in Blender, fix rotation, drag the attachment Empty to the right
spot on the avatar, then run export-accessory.ps1 to produce the final FBX.

.PARAMETER InputPath
Path to the Meshy .fbx file (typically under pipelines/accessories/incoming/...).

.PARAMETER Type
Roblox accessory type. One of: Hat, Hair, Face, Neck, Shoulder, Front, Back, Waist.

.PARAMETER Output
Optional output .blend path. Defaults to
pipelines/accessories/processed/<Type>/<basename>/<basename>.blend.

.PARAMETER Scale
Optional uniform scale override. Per-type defaults are tuned for Meshy's
~10m output and typical accessory sizes; tweak if the mesh comes out wrong.

.EXAMPLE
.\tools\prep-accessory.ps1 -InputPath pipelines/accessories/incoming/Hat/viking/viking.fbx -Type Hat
#>
[CmdletBinding()]
param(
    [Parameter(Mandatory)] [string] $InputPath,
    [Parameter(Mandatory)] [ValidateSet('Hat','Hair','Face','Neck','Shoulder','Front','Back','Waist')] [string] $Type,
    [string] $Output,
    [double] $Scale
)

$ErrorActionPreference = 'Stop'

$blenderExe = if ($env:BLENDER_EXE) { $env:BLENDER_EXE } else { 'C:\Program Files\Blender Foundation\Blender 5.1\blender.exe' }
if (-not (Test-Path $blenderExe)) {
    throw "Blender not found at $blenderExe. Set `$env:BLENDER_EXE to override."
}

$repoRoot = (Resolve-Path "$PSScriptRoot\..").Path
$pyScript = Join-Path $repoRoot 'tools\blender\prep_accessory.py'
$inputAbs = (Resolve-Path $InputPath).Path

if (-not $Output) {
    $base = [IO.Path]::GetFileNameWithoutExtension($inputAbs)
    $Output = Join-Path $repoRoot "pipelines\accessories\processed\$Type\$base\$base.blend"
}
$outDir = Split-Path -Parent $Output
if (-not (Test-Path $outDir)) { New-Item -ItemType Directory -Path $outDir -Force | Out-Null }

$blenderArgs = @('--background', '--python', $pyScript, '--', $inputAbs, $Output, '--type', $Type)
if ($PSBoundParameters.ContainsKey('Scale')) { $blenderArgs += @('--scale', "$Scale") }

& $blenderExe @blenderArgs
if ($LASTEXITCODE -ne 0) { throw "Blender exited with code $LASTEXITCODE" }
Write-Host "OK: $Output"
