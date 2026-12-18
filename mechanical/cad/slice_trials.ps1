# Run the offline slicer for individually oriented PETG parts. The scratch folder
# and the three resolved profile JSON files must live outside the repository.
param(
    [Parameter(Mandatory)][string] $Profiles,
    [Parameter(Mandatory)][string] $Scratch,
    [ValidateSet('u-case','dock','bridge-covers')][string[]] $Kits = @('u-case','dock'),
    [string] $CadPython = 'python',
    [string] $Slicer = 'C:/Program Files/Bambu Studio/bambu-studio.exe'
)
$ErrorActionPreference = 'Stop'
$root = (Resolve-Path -LiteralPath "$PSScriptRoot/../..").Path
$profiles = (Resolve-Path -LiteralPath $Profiles).Path
$work = [System.IO.Path]::GetFullPath($Scratch)
if ($work.StartsWith($root, [StringComparison]::OrdinalIgnoreCase)) { throw 'Use an external scratch directory' }
$machine = Join-Path $profiles 'machine/Bambu Lab X1 Carbon 0.4 nozzle.json'
$processProfile = Join-Path $profiles 'process/0.16mm Optimal @BBL X1C.json'
$filament = Join-Path $profiles 'filament/Generic PETG.json'
$inputs = @{
    $machine = 'D3D28F194EF56EC118304F1D36212600DD5878CBA913F4FAE3E81CE7D9B503D7'
    $processProfile = '6921500467C2BE7DBA678308A24C2F3737B71B1C308C8EB5ED066C69686B9832'
    $filament = '556FF99D832B87D7166E5A09DD10D067004A5C484ABE8615FF0B18ED13CE06BD'
}
foreach ($pair in $inputs.GetEnumerator()) {
    if ((Get-FileHash -LiteralPath $pair.Key).Hash -ne $pair.Value) { throw "Profile changed $($pair.Key)" }
}
foreach ($kit in $Kits) {
    $dir = Join-Path $root "manufacturing/$kit"
    if ($kit -eq 'bridge-covers') {
        $source = (Resolve-Path -LiteralPath "$env:UNDA_RENDER_WORK/pcb-parts").Path
        $models = [System.IO.Directory]::CreateDirectory((Join-Path $work 'oriented')).FullName
        foreach ($shell in 'left','right') {
            Copy-Item -LiteralPath "$source/$shell.stl" -Destination "$models/$shell.stl"
        }
        # The 272 mm cap fits the reference bed diagonally. Keep the exterior face down.
        @'
import math, sys, trimesh
mesh = trimesh.load_mesh(sys.argv[1])
mesh.apply_transform(trimesh.transformations.rotation_matrix(math.pi/4, (0,0,1)))
mesh.apply_translation(-mesh.bounds[0])
assert max(mesh.extents) < 220
mesh.export(sys.argv[2])
'@ | & $CadPython -B - "$source/bridge.stl" "$models/bridge.stl"
        if ($LASTEXITCODE) { throw 'Unable to orient cap' }
        $items = foreach ($shell in 'left','right','bridge') {
            [PSCustomObject]@{ group='rack'; part=$shell }
        }
    } else {
        $items = Import-Csv -LiteralPath "$dir/dimensions.csv"
    }
    $records = foreach ($item in $items) {
        $family = if ($kit -eq 'dock') { 'dock' } else { $item.group }
        $base = if ($kit -eq 'dock') { $dir } elseif ($kit -eq 'bridge-covers') { $models } else { Join-Path $dir $family }
        $model = (Resolve-Path -LiteralPath "$base/$($item.part).stl").Path
        $out = [System.IO.Directory]::CreateDirectory((Join-Path $work "$family/$($item.part)")).FullName
        $options = @('--debug','2','--load-settings',"`"$machine;$processProfile`"",
            '--load-filaments',"`"$filament`"",'--arrange','1','--orient','0','--slice','0',
            '--outputdir',"`"$out`"","`"$model`"")
        $job = Start-Process -FilePath $Slicer -ArgumentList $options -WindowStyle Hidden -Wait -PassThru `
            -WorkingDirectory $out -RedirectStandardOutput "$out/cli.txt" -RedirectStandardError "$out/errors.txt"
        if ($job.ExitCode -ne 0) { throw "Check $out/errors.txt" }
        $report = Get-Content -Raw -LiteralPath "$out/result.json" | ConvertFrom-Json
        $header = Get-Content -LiteralPath "$out/plate_1.gcode" -TotalCount 5
        if ($report.return_code -ne 0 -or $report.sliced_plates.Count -ne 1 -or
            $report.wall_loops -ne 3 -or $report.sparse_infill_density -ne 15 -or
            $header[1] -ne '; BambuStudio 02.09.02.65' -or
            $header[3] -notmatch '^; total layer number: (\d+)') { throw "Unexpected result for $model" }
        $plate = $report.sliced_plates[0]
        Write-Host $family $item.part $plate.warning_message
        [PSCustomObject]@{
            group = $family
            part = $item.part
            layers = $Matches[1]
            PETG_g = [Math]::Round($plate.filaments[0].total_used_g, 2)
            estimated_seconds = [Math]::Round($plate.total_predication)
            slicer_warning = $plate.warning_message
        }
    }
    $records | Export-Csv -LiteralPath "$dir/slice-estimates.csv" -UseQuotes AsNeeded -Encoding utf8
}
