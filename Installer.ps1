# Instalador Profesional - Extractor de Audio
# Este script crea un instalador que aparece en "Agregar o quitar programas"

param(
    [ValidateSet("install", "uninstall")]
    [string]$Action = "install"
)

$AppName = "Extractor de Audio"
$AppVersion = "1.0"
$AppPublisher = "Audio Tools"
$InstallDir = "$env:ProgramFiles\Extractor de Audio"
$UninstallKey = "HKLM:\Software\Microsoft\Windows\CurrentVersion\Uninstall\ExtractorDeAudio"

function Show-Menu {
    Clear-Host
    Write-Host "========================================" -ForegroundColor Cyan
    Write-Host "Extractor de Audio - Instalador" -ForegroundColor Cyan
    Write-Host "========================================" -ForegroundColor Cyan
    Write-Host ""
    Write-Host "1. Instalar" -ForegroundColor Yellow
    Write-Host "2. Desinstalar" -ForegroundColor Yellow
    Write-Host "3. Salir" -ForegroundColor Yellow
    Write-Host ""
    $choice = Read-Host "Elige una opcion (1-3)"
    return $choice
}

function Test-Admin {
    $currentUser = [System.Security.Principal.WindowsIdentity]::GetCurrent()
    $principal = New-Object System.Security.Principal.WindowsPrincipal($currentUser)
    return $principal.IsInRole([System.Security.Principal.WindowsBuiltInRole]::Administrator)
}

function Install-Program {
    Write-Host ""
    Write-Host "Verificando permisos de administrador..." -ForegroundColor Yellow

    if (-not (Test-Admin)) {
        Write-Host "ERROR: Necesitas ejecutar como administrador" -ForegroundColor Red
        Write-Host ""
        Write-Host "Haz clic derecho en PowerShell y selecciona 'Ejecutar como administrador'" -ForegroundColor Yellow
        Read-Host "Presiona Enter para salir"
        exit 1
    }

    Write-Host "OK - Permisos de administrador detectados" -ForegroundColor Green
    Write-Host ""

    # 1. Verificar Python
    Write-Host "1. Verificando Python..." -ForegroundColor Yellow
    $pythonVersion = python --version 2>&1
    if ($LASTEXITCODE -eq 0) {
        Write-Host "   OK - $pythonVersion" -ForegroundColor Green
    } else {
        Write-Host "   ERROR - Python no está instalado" -ForegroundColor Red
        Write-Host "   Descárgalo desde: https://www.python.org/downloads/" -ForegroundColor Yellow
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
        Write-Host "   Instalando FFmpeg (esto puede tardar unos minutos)..." -ForegroundColor Yellow

        $ffmpegDir = "$env:USERPROFILE\AppData\Local\ffmpeg-bin"
        $ffmpegZip = "$env:TEMP\ffmpeg-release.zip"

        $ProgressPreference = 'SilentlyContinue'
        try {
            Invoke-WebRequest -Uri "https://github.com/BtbN/FFmpeg-Builds/releases/download/latest/ffmpeg-master-latest-win64-gpl-shared.zip" -OutFile $ffmpegZip -ErrorAction Stop
            Write-Host "   Descarga completada" -ForegroundColor Green
        } catch {
            Write-Host "   ERROR - No se pudo descargar FFmpeg" -ForegroundColor Red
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

    # 3. Crear directorio de instalación
    Write-Host ""
    Write-Host "3. Instalando archivos..." -ForegroundColor Yellow

    if (Test-Path $InstallDir) {
        Remove-Item $InstallDir -Recurse -Force
    }
    New-Item -ItemType Directory -Path $InstallDir -Force | Out-Null

    $scriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path
    Copy-Item "$scriptDir\extract_audio_simple.py" -Destination $InstallDir -Force
    Copy-Item "$scriptDir\requirements.txt" -Destination $InstallDir -Force

    Write-Host "   Archivos copiados" -ForegroundColor Green

    # 4. Instalar dependencias Python
    Write-Host ""
    Write-Host "4. Instalando dependencias de Python..." -ForegroundColor Yellow

    pip install --quiet --upgrade -r "$InstallDir\requirements.txt"
    if ($LASTEXITCODE -eq 0) {
        Write-Host "   Dependencias instaladas" -ForegroundColor Green
    } else {
        Write-Host "   ERROR - Fallo al instalar dependencias" -ForegroundColor Red
        exit 1
    }

    # 5. Crear acceso directo en Inicio
    Write-Host ""
    Write-Host "5. Creando acceso directo..." -ForegroundColor Yellow

    $startMenuPath = "$env:APPDATA\Microsoft\Windows\Start Menu\Programs\Extractor de Audio"
    if (-not (Test-Path $startMenuPath)) {
        New-Item -ItemType Directory -Path $startMenuPath -Force | Out-Null
    }

    $pythonExe = (Get-Command python).Source
    $shortcutPath = Join-Path $startMenuPath "Extractor de Audio.lnk"

    $shell = New-Object -ComObject WScript.Shell
    $shortcut = $shell.CreateShortcut($shortcutPath)
    $shortcut.TargetPath = $pythonExe
    $shortcut.Arguments = "`"$InstallDir\extract_audio_simple.py`""
    $shortcut.WorkingDirectory = $InstallDir
    $shortcut.IconLocation = $pythonExe
    $shortcut.Description = "Extrae audio de videos"
    $shortcut.Save()

    Write-Host "   Acceso directo creado en el menú Inicio" -ForegroundColor Green

    # 6. Registrar en Windows (para "Agregar o quitar programas")
    Write-Host ""
    Write-Host "6. Registrando en Windows..." -ForegroundColor Yellow

    # Crear script de desinstalación
    $uninstallScript = "$InstallDir\Uninstall.ps1"
    @"
# Script de desinstalación
`$InstallDir = "$InstallDir"
`$UninstallKey = "$UninstallKey"

Remove-Item `$InstallDir -Recurse -Force -ErrorAction SilentlyContinue
Remove-Item "HKLM:\Software\Microsoft\Windows\CurrentVersion\Uninstall\ExtractorDeAudio" -Force -ErrorAction SilentlyContinue
Remove-Item "`$env:APPDATA\Microsoft\Windows\Start Menu\Programs\Extractor de Audio" -Recurse -Force -ErrorAction SilentlyContinue

Write-Host "Desinstalacion completada" -ForegroundColor Green
Start-Sleep -Seconds 2
"@ | Set-Content $uninstallScript

    # Crear entrada en Registro
    if (-not (Test-Path $UninstallKey)) {
        New-Item -Path $UninstallKey -Force | Out-Null
    }

    $uninstallString = "powershell.exe -ExecutionPolicy Bypass -File `"$uninstallScript`""

    New-ItemProperty -Path $UninstallKey -Name "DisplayName" -Value $AppName -Force | Out-Null
    New-ItemProperty -Path $UninstallKey -Name "DisplayVersion" -Value $AppVersion -Force | Out-Null
    New-ItemProperty -Path $UninstallKey -Name "Publisher" -Value $AppPublisher -Force | Out-Null
    New-ItemProperty -Path $UninstallKey -Name "UninstallString" -Value $uninstallString -Force | Out-Null
    New-ItemProperty -Path $UninstallKey -Name "InstallLocation" -Value $InstallDir -Force | Out-Null
    New-ItemProperty -Path $UninstallKey -Name "NoModify" -Value 1 -PropertyType DWORD -Force | Out-Null
    New-ItemProperty -Path $UninstallKey -Name "NoRepair" -Value 1 -PropertyType DWORD -Force | Out-Null

    Write-Host "   Registrado en Windows" -ForegroundColor Green

    Write-Host ""
    Write-Host "========================================" -ForegroundColor Cyan
    Write-Host "Instalacion completada!" -ForegroundColor Cyan
    Write-Host "========================================" -ForegroundColor Cyan
    Write-Host ""
    Write-Host "El programa ya esta disponible en:" -ForegroundColor Green
    Write-Host "  - Menu Inicio > Extractor de Audio" -ForegroundColor Green
    Write-Host "  - Configuracion > Aplicaciones > Aplicaciones instaladas" -ForegroundColor Green
    Write-Host ""
    Read-Host "Presiona Enter para abrir el programa"

    $env:Path = [System.Environment]::GetEnvironmentVariable("Path","Machine") + ";" + [System.Environment]::GetEnvironmentVariable("Path","User")
    & python "$InstallDir\extract_audio_simple.py"
}

function Uninstall-Program {
    Write-Host ""
    Write-Host "Desinstalando..." -ForegroundColor Yellow

    if (Test-Path $InstallDir) {
        Remove-Item $InstallDir -Recurse -Force -ErrorAction SilentlyContinue
    }

    if (Test-Path $UninstallKey) {
        Remove-Item $UninstallKey -Force -ErrorAction SilentlyContinue
    }

    $startMenuPath = "$env:APPDATA\Microsoft\Windows\Start Menu\Programs\Extractor de Audio"
    if (Test-Path $startMenuPath) {
        Remove-Item $startMenuPath -Recurse -Force -ErrorAction SilentlyContinue
    }

    Write-Host "Desinstalacion completada!" -ForegroundColor Green
    Read-Host "Presiona Enter para salir"
}

# Programa principal
if ($Action -eq "install") {
    Install-Program
} elseif ($Action -eq "uninstall") {
    if (-not (Test-Admin)) {
        Write-Host "ERROR: Necesitas ejecutar como administrador" -ForegroundColor Red
        exit 1
    }
    Uninstall-Program
}
