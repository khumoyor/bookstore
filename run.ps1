$root = $PSScriptRoot

Start-Process powershell -ArgumentList "-NoExit", "-File", "$root\start-backend.ps1"
Start-Process powershell -ArgumentList "-NoExit", "-File", "$root\start-frontend.ps1"
