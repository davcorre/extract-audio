# Script alternativo para instalar FFmpeg

$ffmpegDir = "$env:USERPROFILE\AppData\Local\ffmpeg-bin"
$ffmpegZip = "$env:TEMP\ffmpeg-release.zip"

Write-Host "Descargando FFmpeg (versión alternativa)..."
$ProgressPreference = 'SilentlyContinue'

$urls = @(
    "https://github.com/BtbN/FFmpeg-Builds/releases/download/latest/ffmpeg-master-latest-win64-gpl-shared.zip",
    "https://www.gyan.dev/ffmpeg/builds/ffmpeg-release-full.zip"
)

$downloaded = $false

foreach ($url in $urls) {
    try {
        Write-Host "Intentando: $url"
        Invoke-WebRequest -Uri $url -OutFile $ffmpegZip -ErrorAction Stop
        $downloaded = $true
        break
    } catch {
        Write-Host "Error con esta URL, intentando la siguiente..."
    }
}

if (-not $downloaded) {
    Write-Host "No se pudo descargar FFmpeg"
    Write-Host "Por favor, descargalo manualmente desde: https://ffmpeg.org/download.html"
    exit 1
}

Write-Host "Descarga completada. Extrayendo..."

if (Test-Path $ffmpegDir) {
    Remove-Item $ffmpegDir -Recurse -Force
}

New-Item -ItemType Directory -Path $ffmpegDir -Force | Out-Null

Expand-Archive -Path $ffmpegZip -DestinationPath "$env:TEMP\ffmpeg-temp" -Force

$extractedFolder = Get-ChildItem "$env:TEMP\ffmpeg-temp" -Directory | Select-Object -First 1

if ($extractedFolder -and (Test-Path "$($extractedFolder.FullName)\bin")) {
    Copy-Item "$($extractedFolder.FullName)\bin\*" -Destination $ffmpegDir -Recurse -Force
} else {
    Write-Host "Estructura de carpetas inesperada"
    exit 1
}

Remove-Item "$env:TEMP\ffmpeg-temp" -Recurse -Force -ErrorAction SilentlyContinue
Remove-Item $ffmpegZip -Force -ErrorAction SilentlyContinue

$currentPath = [Environment]::GetEnvironmentVariable("PATH", [EnvironmentVariableTarget]::User)

if ($currentPath -notlike "*$ffmpegDir*") {
    $newPath = "$currentPath;$ffmpegDir"
    [Environment]::SetEnvironmentVariable("PATH", $newPath, [EnvironmentVariableTarget]::User)
    Write-Host "Ruta agregada al PATH"
}

Write-Host "Instalacion completada en: $ffmpegDir"
Write-Host "FFmpeg deberia estar disponible despues de reiniciar PowerShell"
