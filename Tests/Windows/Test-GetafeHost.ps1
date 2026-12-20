#requires -Version 5.1
# Probar en una maquina desechable. El inventario real nunca se imprime en CI.
$ErrorActionPreference = 'Stop'
Set-StrictMode -Version 3.0
$probe = Join-Path $PSScriptRoot '..\..\Tools\Unreal\Check-GetafeHost.ps1'
$raw = & $probe -Json
$hostResult = $raw | ConvertFrom-Json
if (-not $hostResult.windowsBuild -or -not $hostResult.cpuX64 -or $hostResult.fixedVolumes.Count -lt 1) {
    throw 'Faltan datos base de la maquina Windows x64 de pruebas'
}
if ($raw -match 'CIMInstance|ComputerName|[a-zA-Z]:\\|SerialNumber|UserName|PSComputerName') {
    throw 'La salida incluye propiedades o rutas privadas'
}
if ($env:GITHUB_ACTIONS -eq 'true' -and (-not $hostResult.msvc.Count -or -not $hostResult.windowsSDK.Count)) {
    throw 'La imagen de Windows no ha detectado MSVC o el SDK en sus rutas habituales'
}

$rejected = $false
try {
    $null = & $probe -EditorRoot '\\invalid.local\shared' -Json
} catch {
    $rejected = $_.Exception.Message -like '*ruta local absoluta*'
}
if (-not $rejected) { throw 'No se rechazo una ruta de red' }

# Los archivos de control son vacios. Nunca ejecutar binarios al inventariar.
$fixture = Join-Path ([System.IO.Path]::GetTempPath()) ('getafe-' + [guid]::NewGuid().ToString('N'))
$build = Join-Path $fixture 'Engine\Build'
$batch = Join-Path $build 'BatchFiles'
$bin = Join-Path $fixture 'Engine\Binaries\Win64'
$null = New-Item -ItemType Directory -Path $bin, $batch -Force
$null = New-Item -ItemType File -Path (Join-Path $bin 'UnrealEditor.exe'), (Join-Path $batch 'Build.bat')
$metadata = Join-Path $build 'Build.version'
Set-Content -LiteralPath $metadata -Value '{"MajorVersion":5,"MinorVersion":9,"PatchVersion":2}' -Encoding ASCII

function Get-CimInstance {
    param([string] $ClassName, [string[]] $Property, [string] $Filter)
    switch ($ClassName) {
        'Win32_OperatingSystem' { throw 'Acceso restringido en C:\Users\Privado' }
        'Win32_Processor' { [pscustomobject]@{ Architecture = 9; Name = 'CPU sintetica' } }
        'Win32_PhysicalMemory' {
            [pscustomobject]@{ Capacity = 8GB }
            [pscustomobject]@{ Capacity = 16GB }
        }
        'Win32_LogicalDisk' {
            if ($Filter -ne 'DriveType=3') { throw 'Filtro de disco ausente' }
            [pscustomobject]@{ FreeSpace = 103GB + 512MB; DeviceID = 'D:' }
        }
        'Win32_VideoController' {
            [pscustomobject]@{ Name = 'GPU 1'; DriverVersion = '1'; AdapterRAM = 123456 }
            [pscustomobject]@{ Name = 'GPU 2'; DriverVersion = '2'; SerialNumber = 'no-compartir' }
        }
    }
}

$data = & $probe -EditorRoot $fixture -Json
$example = $data | ConvertFrom-Json
if ($example.ramGiB -ne 24 -or $example.fixedVolumes[0].freeGiB -ne 103 -or $example.gpu.Count -ne 2) {
    throw 'Inventario sintetico incorrecto'
}
if ($example.windowsBuild -or $data -match 'Privado|no-compartir|123456|[a-zA-Z]:\\') {
    throw 'Error privado o metadatos de la muestra filtrados'
}
if ($example.editor.Count -ne 1 -or $example.editor[0].version -ne '5.9.2' -or
    -not $example.editor[0].buildBat -or $example.editor[0].uat) {
    throw 'Deteccion de version o de herramientas incorrecta'
}
Set-Content -LiteralPath $metadata -Value 'incompleto' -Encoding ASCII
if ((& $probe -EditorRoot $fixture -Json | ConvertFrom-Json).editor.Count) {
    throw 'No se debe afirmar que hay una version cuando faltan los metadatos'
}
Write-Output 'OK | Windows x64, privacidad, rutas locales, memoria, GPU, editor incompleto y metadatos'
