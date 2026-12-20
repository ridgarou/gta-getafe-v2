#requires -Version 5.1
<#
.SYNOPSIS
  Inventario local y de solo lectura para preparar la prueba de Getafe en UE.
.DESCRIPTION
  Ejecutar sin privilegios. No accede a servicios remotos ni inicia programas.
  No guarda archivos. Las comprobaciones son indicios, no certifican el equipo.
  -Json permite revisar la salida reducida antes de compartirla.
#>
[CmdletBinding()]
param(
    [string] $EditorRoot,
    [switch] $Json
)

Set-StrictMode -Version 3.0
$ErrorActionPreference = 'Stop'

function Get-GetafeCimData {
    param([string] $ClassName, [string[]] $Property, [string] $Filter)
    try {
        $parameters = @{ ClassName = $ClassName; Property = $Property }
        if ($Filter) { $parameters.Filter = $Filter }
        Get-CimInstance @parameters
    } catch {
        # Las consultas pueden estar restringidas. No devolver errores con rutas o identificadores.
    }
}

function Get-GetafeVersionFolders {
    param([string] $Directory, [string] $Marker)
    if (-not (Test-Path -LiteralPath $Directory -PathType Container -ErrorAction SilentlyContinue)) {
        return
    }
    foreach ($item in (Get-ChildItem -LiteralPath $Directory -Directory -ErrorAction SilentlyContinue)) {
        if ($item.Name -match '^\d+\.\d+\.\d+(\.\d+)?$' -and
            (Test-Path -LiteralPath (Join-Path $item.FullName $Marker) -PathType Leaf -ErrorAction SilentlyContinue)) {
            $item.Name
        }
    }
}

function Find-GetafeEditor {
    param([string] $Directory)
    if ($Directory -notmatch '^[A-Za-z]:[\\/]') { return }
    $drive = [System.IO.DriveInfo]::new($Directory.Substring(0, 1))
    if ($drive.DriveType -ne [System.IO.DriveType]::Fixed) { return }
    try {
        $engine = Join-Path $Directory 'Engine'
        $metadata = Join-Path $engine 'Build\Build.version'
        if (-not (Test-Path -LiteralPath (Join-Path $engine 'Binaries\Win64\UnrealEditor.exe') -PathType Leaf)) {
            return
        }
        $versionInfo = Get-Content -LiteralPath $metadata -Raw | ConvertFrom-Json
        $numeric = [version]::new(
            [int]$versionInfo.MajorVersion, [int]$versionInfo.MinorVersion, [int]$versionInfo.PatchVersion
        )
        [pscustomobject][ordered]@{
            version = $numeric.ToString()
            buildBat = Test-Path -LiteralPath (Join-Path $engine 'Build\BatchFiles\Build.bat') -PathType Leaf
            uat = Test-Path -LiteralPath (Join-Path $engine 'Build\BatchFiles\RunUAT.bat') -PathType Leaf
        }
    } catch {
        # Si faltan archivos o el formato difiere, no asegurar que se ha encontrado UE.
    }
}

function Get-GetafeHostSummary {
    $osInfo = Get-GetafeCimData 'Win32_OperatingSystem' @('BuildNumber', 'OSArchitecture')
    $memory = @(Get-GetafeCimData 'Win32_PhysicalMemory' @('Capacity'))
    $ram = $null
    if ($memory.Count) {
        $ram = [Math]::Round(($memory | Measure-Object -Property Capacity -Sum).Sum / 1GB, 1)
    }
    $cpuList = @(Get-GetafeCimData 'Win32_Processor' @('Name', 'Architecture'))
    $cards = @(Get-GetafeCimData 'Win32_VideoController' @('Name', 'DriverVersion'))
    $volumes = @(Get-GetafeCimData 'Win32_LogicalDisk' @('DeviceID', 'FreeSpace') 'DriveType=3')
    $programs = [System.Environment]::GetFolderPath('ProgramFiles')
    $programs32 = [System.Environment]::GetFolderPath('ProgramFilesX86')
    $compiler = @(
        foreach ($year in '2022', '18', '2026') {
            $vs = Join-Path $programs "Microsoft Visual Studio\$year"
            if (-not (Test-Path -LiteralPath $vs -PathType Container)) { continue }
            foreach ($edition in (Get-ChildItem -LiteralPath $vs -Directory -ErrorAction SilentlyContinue)) {
                Get-GetafeVersionFolders (Join-Path $edition.FullName 'VC\Tools\MSVC') 'bin\Hostx64\x64\cl.exe'
            }
        }
    )
    $kits = Join-Path $programs32 'Windows Kits\10'
    $sdk = @(
        foreach ($ver in (Get-GetafeVersionFolders (Join-Path $kits 'Include') 'um\Windows.h')) {
            if (Test-Path -LiteralPath (Join-Path $kits "Lib\$ver\um\x64\kernel32.lib") -PathType Leaf) {
                $ver
            }
        }
    )
    $directories = @()
    if ($EditorRoot) {
        $directories += $EditorRoot
    } else {
        $epic = Join-Path $programs 'Epic Games'
        if (Test-Path -LiteralPath $epic -PathType Container) {
            foreach ($dir in (Get-ChildItem -LiteralPath $epic -Filter 'UE_5.*' -Directory -ErrorAction SilentlyContinue)) {
                $directories += $dir.FullName
            }
        }
    }
    $systemBuild = $null
    $architecture = $null
    $x64 = $null
    if ($osInfo) {
        $systemBuild = $osInfo.BuildNumber
        $architecture = $osInfo.OSArchitecture
    }
    if ($cpuList.Count) { $x64 = $cpuList[0].Architecture -eq 9 }
    [pscustomobject][ordered]@{
        windowsBuild = $systemBuild
        windowsArchitecture = $architecture
        cpu = @($cpuList | ForEach-Object { $_.Name.Trim() } | Sort-Object -Unique)
        cpuX64 = $x64
        ramGiB = $ram
        gpu = @($cards | ForEach-Object {
            [pscustomobject][ordered]@{ model = $_.Name; driver = $_.DriverVersion }
        })
        fixedVolumes = @($volumes | Where-Object { $null -ne $_.FreeSpace -and $_.DeviceID -match '^[A-Za-z]:$' } |
            ForEach-Object {
                [pscustomobject][ordered]@{ drive = $_.DeviceID; freeGiB = [Math]::Floor($_.FreeSpace / 1GB) }
            })
        editor = @(foreach ($dir in $directories) { Find-GetafeEditor $dir })
        msvc = @($compiler | Sort-Object -Unique)
        windowsSDK = @($sdk | Sort-Object -Unique)
    }
}

if ($env:OS -ne 'Windows_NT' -or -not [Environment]::Is64BitProcess) {
    throw 'Usa Windows PowerShell o PowerShell de 64 bits en Windows.'
}
if ($EditorRoot -and $EditorRoot -notmatch '^[A-Za-z]:[\\/]') {
    throw 'Usa una ruta local absoluta para EditorRoot, por ejemplo D:\Epic\UE_5.9.'
}
$report = Get-GetafeHostSummary
if (-not $Json) {
    Write-Output 'Getafe | Inventario de desarrollo Win64. Ningun dato se envia ni se guarda.'
    Write-Output 'Una lista vacia o un valor null indica que no se pudo comprobar el dato.'
}
$report | ConvertTo-Json -Depth 4
if (-not $Json) {
    Write-Output 'Confirma la memoria dedicada en Administrador de tareas > Rendimiento > GPU.'
    Write-Output 'Comprueba que el volumen de trabajo sea SSD. Aun falta compilar y probar el proyecto.'
}
