param([int]$Port = 8765)
$ErrorActionPreference = 'Stop'
$taskRoot = $PSScriptRoot
$taskPython = Join-Path $taskRoot '.venv\Scripts\python.exe'
if (-not (Test-Path -LiteralPath $taskPython)) {
    throw 'Create the local Python environment first. See docs/ui_guide.md for installation commands.'
}
$taskUrl = "http://127.0.0.1:$Port"
$taskReady = $false
try {
    $taskHealth = Invoke-RestMethod "$taskUrl/api/health" -TimeoutSec 2
    $taskReady = $taskHealth.service -eq 'Bioforge local workbench'
} catch { }
if (-not $taskReady) {
    $taskLogDir = Join-Path $taskRoot 'runs\ui'
    New-Item -ItemType Directory -Force -Path $taskLogDir | Out-Null
    $taskProcess = Start-Process -FilePath $taskPython -ArgumentList '-m','bioforge_ui','--port',$Port -WorkingDirectory $taskRoot -WindowStyle Hidden -RedirectStandardOutput (Join-Path $taskLogDir 'server_stdout.log') -RedirectStandardError (Join-Path $taskLogDir 'server_stderr.log') -PassThru
    $taskProcess.Id | Set-Content -LiteralPath (Join-Path $taskLogDir 'server.pid')
    for ($taskAttempt = 0; $taskAttempt -lt 40; $taskAttempt++) {
        try {
            $taskHealth = Invoke-RestMethod "$taskUrl/api/health" -TimeoutSec 2
            if ($taskHealth.service -eq 'Bioforge local workbench') { $taskReady = $true; break }
        } catch { }
        Start-Sleep -Milliseconds 500
    }
}
if (-not $taskReady) { throw "The Bioforge server did not become ready. Check runs/ui/server_stderr.log or try another -Port." }
Start-Process $taskUrl
Write-Output "Bioforge is ready at $taskUrl"
