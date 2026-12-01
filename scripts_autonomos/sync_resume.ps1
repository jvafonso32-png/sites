param(
    [string]$SandboxUploadsDir = ""
)

$files = @(
    "Resume_Joao_Victor_Afonso_Pessoa_EN.pdf",
    "Curriculo_Joao_Victor_Afonso_Pessoa.pdf"
)

$desktop = [Environment]::GetFolderPath('Desktop')

foreach ($name in $files) {
    $source = Join-Path "D:\agentes\workspace" $name
    if (-not (Test-Path $source)) {
        Write-Error "Source resume not found: $source"
        exit 1
    }
    Copy-Item -Force $source (Join-Path $desktop $name)
    Write-Output "Synced to Desktop: $(Join-Path $desktop $name)"

    if ($SandboxUploadsDir -ne "") {
        New-Item -ItemType Directory -Force -Path $SandboxUploadsDir | Out-Null
        Copy-Item -Force $source (Join-Path $SandboxUploadsDir $name)
        Write-Output "Synced to Sandbox: $(Join-Path $SandboxUploadsDir $name)"
    }
}
