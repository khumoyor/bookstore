$env:Path = [System.Environment]::GetEnvironmentVariable('Path','Machine') + ';' + [System.Environment]::GetEnvironmentVariable('Path','User')

Set-Location $PSScriptRoot\bookstore-frontend

npm install --silent
npm run dev
