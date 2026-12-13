$ErrorActionPreference = 'Stop'
Set-Location -LiteralPath $PSScriptRoot
if (-not (Test-Path -LiteralPath 'frontend\dist\index.html')) {
    throw 'Frontend build missing. Run .\setup.ps1 first.'
}
$chosenPort = $null
foreach ($candidatePort in 8000..8010) {
    $listener = [System.Net.Sockets.TcpListener]::new([System.Net.IPAddress]::Loopback, $candidatePort)
    try { $listener.Start(); $chosenPort = $candidatePort; break }
    catch [System.Net.Sockets.SocketException] { }
    finally { $listener.Stop() }
}
if ($null -eq $chosenPort) { throw 'No free local port from 8000 to 8010.' }
Write-Host "CHIEF is starting at http://127.0.0.1:$chosenPort"
Write-Host 'Press Ctrl+C to stop. Gemini is optional and all actions are simulations.'
python -m uvicorn product_api:app --host 127.0.0.1 --port $chosenPort --no-access-log
