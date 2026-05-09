# Start `rojo serve` in the background for the AssetWorkshop project.
# Idempotent: skips spawning if something is already listening on 34872.
# Server output -> .rojo-serve.log / .rojo-serve.err.log
# Hook firing log -> .rojo-serve.hook.log

$ErrorActionPreference = 'SilentlyContinue'

$workshop = 'C:\OneDrive\Documents\RobloxProjects\AssetWorkshop'
$hookLog  = "$workshop\.rojo-serve.hook.log"
$timestamp = Get-Date -Format 'yyyy-MM-dd HH:mm:ss'

if (Get-NetTCPConnection -LocalPort 34872 -State Listen) {
    "[$timestamp] skip: rojo already listening on 34872" | Out-File -FilePath $hookLog -Append -Encoding utf8
    exit 0
}

"[$timestamp] starting rojo serve" | Out-File -FilePath $hookLog -Append -Encoding utf8

Start-Process `
    -FilePath 'rojo' `
    -ArgumentList 'serve' `
    -WorkingDirectory $workshop `
    -RedirectStandardOutput "$workshop\.rojo-serve.log" `
    -RedirectStandardError "$workshop\.rojo-serve.err.log" `
    -WindowStyle Hidden
