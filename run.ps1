# Ejecutar el programa con ventana oculta

$scriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path
$programFile = Join-Path $scriptDir "extract_audio_simple.py"

# Verificar que el archivo existe
if (-not (Test-Path $programFile)) {
    [System.Windows.Forms.MessageBox]::Show("Error: No se encuentra el archivo $programFile", "Error")
    exit 1
}

# Ejecutar Python sin mostrar ventana
$pinfo = New-Object System.Diagnostics.ProcessStartInfo
$pinfo.FileName = "python.exe"
$pinfo.Arguments = "`"$programFile`""
$pinfo.UseShellExecute = $false
$pinfo.RedirectStandardOutput = $false
$pinfo.RedirectStandardError = $false
$pinfo.CreateNoWindow = $true
$pinfo.WorkingDirectory = $scriptDir

$p = [System.Diagnostics.Process]::Start($pinfo)
$p.WaitForExit()
