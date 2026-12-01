param(
    [Parameter(Mandatory=$true)]
    [int]$Port
)

$connections = Get-NetTCPConnection -LocalPort $Port -ErrorAction SilentlyContinue
if ($connections) {
    $pids = $connections | Select-Object -ExpandProperty OwningProcess -Unique
    foreach ($id in $pids) {
        if ($id -gt 4) {
            $proc = Get-Process -Id $id -ErrorAction SilentlyContinue
            $procName = if ($proc) { $proc.ProcessName } else { "Unknown" }
            Stop-Process -Id $id -Force -ErrorAction SilentlyContinue
            $msg = "$(Get-Date -Format 'o') - [SENTINELA] Porta $Port liberada. Processo encerrado: $procName (PID: $id)"
            Write-Output $msg
            $msg | Add-Content -Path "d:\agentes\logs\sentinela.log" -Encoding utf8
        }
    }
} else {
    Write-Output "[SENTINELA] Nenhum processo ativo encontrado na porta $Port."
}
