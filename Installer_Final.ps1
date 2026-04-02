# Instalador Simplificado - Extractor de Audio
# No requiere permisos de administrador

$AppName = "Extractor de Audio"
$InstallDir = "$env:LOCALAPPDATA\Extractor de Audio"

# Obtener ubicacion de los archivos
$sourceDir = Get-Location

Write-Host "=======================================" -ForegroundColor Cyan
Write-Host "Extractor de Audio - Instalador" -ForegroundColor Cyan
Write-Host "=======================================" -ForegroundColor Cyan
Write-Host ""

# Verificar archivos necesarios
$requiredFiles = @("extract_audio_simple.py", "requirements.txt", "run.ps1")
$missingFiles = @()

foreach ($file in $requiredFiles) {
    if (-not (Test-Path (Join-Path $sourceDir $file))) {
        $missingFiles += $file
    }
}

if ($missingFiles.Count -gt 0) {
    Write-Host "ERROR: Faltan archivos:" -ForegroundColor Red
    foreach ($file in $missingFiles) {
        Write-Host "  - $file" -ForegroundColor Red
    }
    Read-Host "Presiona Enter para salir"
    exit 1
}

# 1. Verificar Python
Write-Host "1. Verificando Python..." -ForegroundColor Yellow
$pythonVersion = python --version 2>&1
if ($LASTEXITCODE -eq 0) {
    Write-Host "   OK - $pythonVersion" -ForegroundColor Green
} else {
    Write-Host "   ERROR - Python no está instalado" -ForegroundColor Red
    Read-Host "   Presiona Enter para salir"
    exit 1
}

# 2. Instalar FFmpeg
Write-Host ""
Write-Host "2. Verificando FFmpeg..." -ForegroundColor Yellow
$ffmpegPath = "$env:USERPROFILE\AppData\Local\ffmpeg-bin\ffmpeg.exe"

if (Test-Path $ffmpegPath) {
    Write-Host "   OK - FFmpeg ya está instalado" -ForegroundColor Green
} else {
    Write-Host "   Descargando FFmpeg..." -ForegroundColor Yellow

    $ffmpegDir = "$env:USERPROFILE\AppData\Local\ffmpeg-bin"
    $ffmpegZip = "$env:TEMP\ffmpeg-release.zip"

    $ProgressPreference = 'SilentlyContinue'
    try {
        Invoke-WebRequest -Uri "https://github.com/BtbN/FFmpeg-Builds/releases/download/latest/ffmpeg-master-latest-win64-gpl-shared.zip" -OutFile $ffmpegZip -ErrorAction Stop
        Write-Host "   Descarga completada" -ForegroundColor Green
    } catch {
        Write-Host "   ERROR - No se pudo descargar FFmpeg" -ForegroundColor Red
        Read-Host "   Presiona Enter para salir"
        exit 1
    }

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

    $currentPath = [Environment]::GetEnvironmentVariable("PATH", [EnvironmentVariableTarget]::User)
    if ($currentPath -notlike "*$ffmpegDir*") {
        $newPath = "$currentPath;$ffmpegDir"
        [Environment]::SetEnvironmentVariable("PATH", $newPath, [EnvironmentVariableTarget]::User)
    }

    Write-Host "   FFmpeg instalado correctamente" -ForegroundColor Green
}

# 3. Instalar archivos
Write-Host ""
Write-Host "3. Instalando archivos..." -ForegroundColor Yellow

if (Test-Path $InstallDir) {
    Remove-Item $InstallDir -Recurse -Force -ErrorAction SilentlyContinue
}
New-Item -ItemType Directory -Path $InstallDir -Force | Out-Null

Copy-Item (Join-Path $sourceDir "extract_audio_simple.py") -Destination $InstallDir -Force
Copy-Item (Join-Path $sourceDir "requirements.txt") -Destination $InstallDir -Force
Copy-Item (Join-Path $sourceDir "run.ps1") -Destination $InstallDir -Force

Write-Host "   Archivos instalados en: $InstallDir" -ForegroundColor Green

# 4. Instalar dependencias Python
Write-Host ""
Write-Host "4. Instalando dependencias de Python..." -ForegroundColor Yellow

pip install --quiet --upgrade -r "$InstallDir\requirements.txt"
if ($LASTEXITCODE -eq 0) {
    Write-Host "   Dependencias instaladas" -ForegroundColor Green
} else {
    Write-Host "   ERROR - Fallo al instalar dependencias" -ForegroundColor Red
    Read-Host "   Presiona Enter para salir"
    exit 1
}

# 5. Crear acceso directo en Menú Inicio
Write-Host ""
Write-Host "5. Creando acceso directo..." -ForegroundColor Yellow

$startMenuPath = "$env:APPDATA\Microsoft\Windows\Start Menu\Programs\Extractor de Audio"
if (-not (Test-Path $startMenuPath)) {
    New-Item -ItemType Directory -Path $startMenuPath -Force | Out-Null
}

$psFile = "$InstallDir\run.ps1"
$shortcutPath = Join-Path $startMenuPath "Extractor de Audio.lnk"

$shell = New-Object -ComObject WScript.Shell
$shortcut = $shell.CreateShortcut($shortcutPath)
$shortcut.TargetPath = "powershell.exe"
$shortcut.Arguments = "-ExecutionPolicy Bypass -WindowStyle Hidden -File `"$psFile`""
$shortcut.WorkingDirectory = $InstallDir
$shortcut.Description = "Extrae audio de videos"
$shortcut.Save()

Write-Host "   Acceso directo creado" -ForegroundColor Green

# 6. Crear acceso directo en el Escritorio
$desktopPath = [Environment]::GetFolderPath([Environment+SpecialFolder]::Desktop)
$desktopShortcut = Join-Path $desktopPath "Extractor de Audio.lnk"

$shortcut = $shell.CreateShortcut($desktopShortcut)
$shortcut.TargetPath = "powershell.exe"
$shortcut.Arguments = "-ExecutionPolicy Bypass -WindowStyle Hidden -File `"$psFile`""
$shortcut.WorkingDirectory = $InstallDir
$shortcut.Description = "Extrae audio de videos"
$shortcut.Save()

Write-Host "   Acceso directo en Escritorio creado" -ForegroundColor Green

# Mensaje final
Write-Host ""
Write-Host "=======================================" -ForegroundColor Cyan
Write-Host "¡Instalacion completada!" -ForegroundColor Cyan
Write-Host "=======================================" -ForegroundColor Cyan
Write-Host ""
Write-Host "El programa está disponible en:" -ForegroundColor Green
Write-Host "  - Menu Inicio > Extractor de Audio" -ForegroundColor Green
Write-Host "  - Escritorio > Extractor de Audio" -ForegroundColor Green
Write-Host ""
Write-Host "Ubicacion de instalacion: $InstallDir" -ForegroundColor Gray
Write-Host ""
Read-Host "Presiona Enter para abrir el programa"

# Ejecutar
$env:Path = [System.Environment]::GetEnvironmentVariable("Path","Machine") + ";" + [System.Environment]::GetEnvironmentVariable("Path","User")
& python "$InstallDir\extract_audio_simple.py"
