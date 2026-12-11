param(
    [ValidateSet("app-image", "exe", "msi")]
    [string]$PackageType = "app-image",
    [string]$AppVersion = "1.0.0"
)

$ErrorActionPreference = "Stop"

$RepoRoot = Split-Path -Parent $PSScriptRoot
$AppName = "PC Automation Command Center"
$JarName = "pc-automation-command-center.jar"
$BuildDir = Join-Path $RepoRoot "build"
$ClassesDir = Join-Path $BuildDir "classes"
$InputDir = Join-Path $BuildDir "input"
$StagedScriptsDir = Join-Path $BuildDir "scripts"
$DistDir = Join-Path $RepoRoot "dist"

function Resolve-JdkBin {
    if ($env:JAVA_HOME -and (Test-Path (Join-Path $env:JAVA_HOME "bin\jpackage.exe"))) {
        return (Join-Path $env:JAVA_HOME "bin")
    }

    $jpackageCmd = Get-Command jpackage -ErrorAction SilentlyContinue
    if ($jpackageCmd) {
        return Split-Path -Parent $jpackageCmd.Source
    }

    $jdkDirs = Get-ChildItem "$env:USERPROFILE\.jdks", "C:\Program Files\Java", "C:\Program Files\Eclipse Adoptium" -Directory -ErrorAction SilentlyContinue |
        Sort-Object Name -Descending
    foreach ($dir in $jdkDirs) {
        $bin = Join-Path $dir.FullName "bin"
        if (Test-Path (Join-Path $bin "jpackage.exe")) {
            return $bin
        }
    }

    throw "Could not find jpackage.exe. Set JAVA_HOME to a JDK 17+ installation."
}

$JdkBin = Resolve-JdkBin
$Javac = Join-Path $JdkBin "javac.exe"
$Jar = Join-Path $JdkBin "jar.exe"
$Jpackage = Join-Path $JdkBin "jpackage.exe"

Write-Host "Using JDK from: $JdkBin"

if (Test-Path $BuildDir) { Remove-Item $BuildDir -Recurse -Force }
if (Test-Path $DistDir) { Remove-Item $DistDir -Recurse -Force }

New-Item -ItemType Directory -Path $ClassesDir, $InputDir, $StagedScriptsDir, $DistDir | Out-Null

Write-Host "Compiling Java sources..."
& $Javac -d $ClassesDir (Join-Path $RepoRoot "src\AutomationApp.java")
if ($LASTEXITCODE -ne 0) { throw "javac failed with exit code $LASTEXITCODE" }

Write-Host "Creating executable JAR..."
$JarPath = Join-Path $InputDir $JarName
& $Jar --create --file $JarPath --main-class AutomationApp -C $ClassesDir .
if ($LASTEXITCODE -ne 0) { throw "jar failed with exit code $LASTEXITCODE" }

Copy-Item (Join-Path $RepoRoot "scripts\*.py") -Destination $StagedScriptsDir

$JpackageArgs = @(
    "--type", $PackageType,
    "--name", $AppName,
    "--app-version", $AppVersion,
    "--vendor", "PC Automation Command Center",
    "--input", $InputDir,
    "--main-jar", $JarName,
    "--main-class", "AutomationApp",
    "--app-content", $StagedScriptsDir,
    "--dest", $DistDir
)

if ($PackageType -in @("exe", "msi")) {
    $JpackageArgs += @("--win-dir-chooser", "--win-menu", "--win-shortcut")
}

Write-Host "Running jpackage ($PackageType)..."
& $Jpackage @JpackageArgs
if ($LASTEXITCODE -ne 0) { throw "jpackage failed with exit code $LASTEXITCODE" }

Write-Host "Build complete! Output in: $DistDir"
