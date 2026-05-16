# Start React frontend (proxies /api to backend :8000)
Set-Location $PSScriptRoot\frontend
if (-not (Test-Path ".\.env")) {
    Copy-Item .\.env.example .\.env
}
npm install
Write-Host "Frontend: http://localhost:3000"
npm run dev
