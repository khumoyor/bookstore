Set-Location $PSScriptRoot\bookstore-backend

if (-not (Test-Path 'venv')) {
    python -m venv venv
}

.\venv\Scripts\python.exe -m pip install -r requirements.txt --quiet
.\venv\Scripts\python.exe manage.py migrate
.\venv\Scripts\python.exe manage.py seed_data
.\venv\Scripts\python.exe manage.py runserver
