# Script para instalar FFmpeg automaticamente en Windows
# Ejecutar con: powershell -ExecutionPolicy Bypass -File instalar_ffmpeg.ps1

$ffmpegDir = "$env:USERPROFILE\AppData\Local\ffmpeg"
$ffmpegBin = "$ffmpegDir\bin"
$ffmpegZip = "$env:TEMP\ffmpeg.zip"

Write-Host "========================================"
Write-Host "Instalador de FFmpeg para Windows"
Write-Host "========================================"
Write-Host ""

if (Test-Path "$ffmpegBin\ffmpeg.exe") {
    Write-Host "FFmpeg ya esta instalado en: $ffmpegBin"
    exit 0
}

Write-Host "Descargando FFmpeg..."

$ProgressPreference = 'SilentlyContinue'
$url = "https://www.gyan.dev/ffmpeg/builds/ffmpeg-release-essentials.zip"

try {
    Invoke-WebRequest -Uri $url -OutFile $ffmpegZip
    Write-Host "Descarga completada"
} catch {
    Write-Host "Error al descargar FFmpeg"
    Write-Host "Por favor, descargalo manualmente desde:"
    Write-Host "https://ffmpeg.org/download.html"
    Read-Host "Presiona Enter para salir"
    exit 1
}

Write-Host "Extrayendo FFmpeg..."

if (-not (Test-Path $ffmpegDir)) {
    New-Item -ItemType Directory -Path $ffmpegDir -Force | Out-Null
}

Expand-Archive -Path $ffmpegZip -DestinationPath $env:TEMP -Force

$extractedFolder = Get-ChildItem "$env:TEMP" -Filter "ffmpeg-*" -Directory | Select-Object -First 1

if ($extractedFolder) {
    Copy-Item "$($extractedFolder.FullName)\bin\*" -Destination $ffmpegBin -Force -ErrorAction SilentlyContinue
    Remove-Item $extractedFolder.FullName -Recurse -Force
}

Remove-Item $ffmpegZip -Force

Write-Host "Extraccion completada"

$currentPath = [Environment]::GetEnvironmentVariable("PATH", [EnvironmentVariableTarget]::User)

if ($currentPath -notlike "*$ffmpegBin*") {
    Write-Host "Agregando FFmpeg al PATH..."
    $newPath = "$currentPath;$ffmpegBin"
    [Environment]::SetEnvironmentVariable("PATH", $newPath, [EnvironmentVariableTarget]::User)
    Write-Host "PATH actualizado"
    Write-Host "Nota: Necesitas reiniciar PowerShell o CMD para que los cambios surtan efecto"
}

Write-Host ""
Write-Host "Verificando instalacion..."
$env:Path = [System.Environment]::GetEnvironmentVariable("Path","Machine") + ";" + [System.Environment]::GetEnvironmentVariable("Path","User")

try {
    $version = & ffmpeg -version 2>&1 | Select-Object -First 1
    Write-Host "FFmpeg instalado correctamente"
    Write-Host "Ubicacion: $ffmpegBin"
    Write-Host ""
    Write-Host "Version: $version"
} catch {
    Write-Host "FFmpeg instalado pero no se detecta en PATH"
    Write-Host "Por favor, reinicia PowerShell o CMD y vuelve a intentar"
}

Write-Host ""
Write-Host "========================================"
Write-Host "Instalacion completada!"
Write-Host "========================================"
