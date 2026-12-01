# MÓDULO DE KILL SWITCH — SENTINELA CHROMIUM / PLAYWRIGHT
# Rastreia e encerra exclusivamente processos orfaos do Chromium/Playwright (chromium-1254 / chrome-headless-shell)

$targets = @('chrome-headless-shell', 'chromium')
$killedCount = 0

foreach ($name in $targets) {
    $procs = Get-Process -Name $name -ErrorAction SilentlyContinue
    if ($procs) {
        foreach ($p in $procs) {
            Stop-Process -Id $p.Id -Force -ErrorAction SilentlyContinue
            $killedCount++
            $msg = "$(Get-Date -Format 'o') - [SENTINELA-WEB] Processo headless encerrado: $($p.ProcessName) (PID: $($p.Id))"
            Write-Output $msg
            $msg | Add-Content -Path "d:\agentes\logs\sentinela.log" -Encoding utf8
        }
    }
}

# Verifica processos chrome.exe cujo caminho venha de ms-playwright
$pwChromes = Get-CimInstance Win32_Process -Filter "Name = 'chrome.exe'" -ErrorAction SilentlyContinue |
    Where-Object { $_.ExecutablePath -like "*ms-playwright*" }

foreach ($c in $pwChromes) {
    Stop-Process -Id $c.ProcessId -Force -ErrorAction SilentlyContinue
    $killedCount++
    $msg = "$(Get-Date -Format 'o') - [SENTINELA-WEB] Processo ms-playwright chrome.exe encerrado (PID: $($c.ProcessId))"
    Write-Output $msg
    $msg | Add-Content -Path "d:\agentes\logs\sentinela.log" -Encoding utf8
}

if ($killedCount -eq 0) {
    Write-Output "[SENTINELA-WEB] Nenhum processo orfao do Chromium/Playwright detectado em memoria."
} else {
    Write-Output "[SENTINELA-WEB] Total de processos encerrados: $killedCount"
}
