# Start FastAPI backend on http://127.0.0.1:8000
Set-Location $PSScriptRoot\backend
$env:PYTHONPATH = "."
if (-not (Test-Path ".\.venv\Scripts\uvicorn.exe")) {
    python -m venv .venv
    .\.venv\Scripts\pip install -r requirements.txt
}
if (-not (Test-Path ".\.env")) {
    Copy-Item .\.env.example .\.env
    Write-Host "Created .env — add your GEMINI_API_KEY from https://aistudio.google.com/apikey"
}
Write-Host "Backend: http://127.0.0.1:8000  |  Docs: http://127.0.0.1:8000/docs"
.\.venv\Scripts\uvicorn.exe main:app --host 127.0.0.1 --port 8000 --reload
