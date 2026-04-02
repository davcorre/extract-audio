# Instalador todo-en-uno para Extractor de Audio
# Haz clic derecho -> Ejecutar con PowerShell

Write-Host "========================================" -ForegroundColor Cyan
Write-Host "Extractor de Audio - Instalacion" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

# Obtener ubicacion del script
$scriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path

# 1. Verificar Python
Write-Host "1. Verificando Python..." -ForegroundColor Yellow
$pythonVersion = python --version 2>&1
if ($LASTEXITCODE -eq 0) {
    Write-Host "   OK - Python detectado: $pythonVersion" -ForegroundColor Green
} else {
    Write-Host "   ERROR - Python no esta instalado" -ForegroundColor Red
    Write-Host "   Descargalo desde: https://www.python.org/downloads/" -ForegroundColor Yellow
    Read-Host "   Presiona Enter para salir"
    exit 1
}

# 2. Verificar FFmpeg
Write-Host ""
Write-Host "2. Verificando FFmpeg..." -ForegroundColor Yellow

$ffmpegPath = "$env:USERPROFILE\AppData\Local\ffmpeg-bin\ffmpeg.exe"

if (Test-Path $ffmpegPath) {
    Write-Host "   OK - FFmpeg detectado" -ForegroundColor Green
} else {
    Write-Host "   Instalando FFmpeg..." -ForegroundColor Yellow

    $ffmpegDir = "$env:USERPROFILE\AppData\Local\ffmpeg-bin"
    $ffmpegZip = "$env:TEMP\ffmpeg-release.zip"

    # Descargar FFmpeg
    $ProgressPreference = 'SilentlyContinue'
    try {
        Invoke-WebRequest -Uri "https://github.com/BtbN/FFmpeg-Builds/releases/download/latest/ffmpeg-master-latest-win64-gpl-shared.zip" -OutFile $ffmpegZip -ErrorAction Stop
        Write-Host "   Descarga completada" -ForegroundColor Green
    } catch {
        Write-Host "   ERROR - No se pudo descargar FFmpeg" -ForegroundColor Red
        exit 1
    }

    # Extraer
    if (Test-Path $ffmpegDir) {
        Remove-Item $ffmpegDir -Recurse -Force
    }
    New-Item -ItemType Directory -Path $ffmpegDir -Force | Out-Null

    Expand-Archive -Path $ffmpegZip -DestinationPath "$env:TEMP\ffmpeg-temp" -Force

    $extractedFolder = Get-ChildItem "$env:TEMP\ffmpeg-temp" -Directory | Select-Object -First 1
    if ($extractedFolder -and (Test-Path "$($extractedFolder.FullName)\bin")) {
        Copy-Item "$($extractedFolder.FullName)\bin\*" -Destination $ffmpegDir -Recurse -Force
    }

    Remove-Item "$env:TEMP\ffmpeg-temp" -Recurse -Force -ErrorAction SilentlyContinue
    Remove-Item $ffmpegZip -Force -ErrorAction SilentlyContinue

    # Agregar al PATH
    $currentPath = [Environment]::GetEnvironmentVariable("PATH", [EnvironmentVariableTarget]::User)
    if ($currentPath -notlike "*$ffmpegDir*") {
        $newPath = "$currentPath;$ffmpegDir"
        [Environment]::SetEnvironmentVariable("PATH", $newPath, [EnvironmentVariableTarget]::User)
    }

    Write-Host "   FFmpeg instalado correctamente" -ForegroundColor Green
}

# 3. Instalar dependencias de Python
Write-Host ""
Write-Host "3. Instalando dependencias de Python..." -ForegroundColor Yellow

$requirementsFile = Join-Path $scriptDir "requirements.txt"
if (Test-Path $requirementsFile) {
    pip install --quiet --upgrade -r $requirementsFile
    if ($LASTEXITCODE -eq 0) {
        Write-Host "   Dependencias instaladas correctamente" -ForegroundColor Green
    } else {
        Write-Host "   ERROR - Fallo al instalar dependencias" -ForegroundColor Red
        exit 1
    }
} else {
    Write-Host "   ERROR - requirements.txt no encontrado" -ForegroundColor Red
    exit 1
}

# 4. Crear acceso directo en el escritorio
Write-Host ""
Write-Host "4. Creando acceso directo..." -ForegroundColor Yellow

$desktopPath = [Environment]::GetFolderPath([Environment+SpecialFolder]::Desktop)
$shortcutPath = Join-Path $desktopPath "Extractor de Audio.lnk"

$pythonExe = (Get-Command python).Source
$scriptPath = Join-Path $scriptDir "extract_audio_simple.py"

$shell = New-Object -ComObject WScript.Shell
$shortcut = $shell.CreateShortcut($shortcutPath)
$shortcut.TargetPath = $pythonExe
$shortcut.Arguments = "`"$scriptPath`""
$shortcut.WorkingDirectory = $scriptDir
$shortcut.IconLocation = $pythonExe
$shortcut.Save()

Write-Host "   Acceso directo creado en el escritorio" -ForegroundColor Green

# 5. Ejecutar programa
Write-Host ""
Write-Host "========================================" -ForegroundColor Cyan
Write-Host "Instalacion completada!" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""
Write-Host "Iniciando el programa..." -ForegroundColor Green
Write-Host ""

$env:Path = [System.Environment]::GetEnvironmentVariable("Path","Machine") + ";" + [System.Environment]::GetEnvironmentVariable("Path","User")

$pythonScript = Join-Path $scriptDir "extract_audio_simple.py"
& python $pythonScript
