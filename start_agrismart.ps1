# Starts AgriSmart AI Backend (127.0.0.1:8005) and Frontend (localhost:5173)
$root = Split-Path -Parent $MyInvocation.MyCommand.Path
Start-Process powershell -ArgumentList "-NoExit", "-Command", "cd `"$root\backend`"; .\.venv\Scripts\python.exe manage.py runserver 127.0.0.1:8005"
Start-Process powershell -ArgumentList "-NoExit", "-Command", "cd `"$root\frontend`"; npm run dev"
Write-Host "AgriSmart AI servers launched!" -ForegroundColor Green
Write-Host "Frontend: http://localhost:5173"
Write-Host "Backend API & Swagger Docs: http://127.0.0.1:8005/api/docs/"
