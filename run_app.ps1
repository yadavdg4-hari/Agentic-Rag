# Check if Ollama is running
$ollamaUrl = "http://localhost:11434"
try {
    $response = Invoke-WebRequest -Uri $ollamaUrl -Method Head -ErrorAction Stop
    Write-Host "[OK] Ollama is running." -ForegroundColor Green
}
catch {
    Write-Host "[ERROR] Ollama is NOT running!" -ForegroundColor Red
    Write-Host "Please start it by running 'ollama serve' in a separate terminal."
    exit 1
}

# Activate Virtual Environment
$venvPath = ".\venv\Scripts\Activate.ps1"
if (Test-Path $venvPath) {
    Write-Host "[INFO] Activating virtual environment..." -ForegroundColor Cyan
    . $venvPath
}
else {
    Write-Host "[WARN] Virtual environment not found at $venvPath" -ForegroundColor Yellow
}

# Run the App
Write-Host "[START] Starting RAG Q&A System..." -ForegroundColor Green
Write-Host "[INFO] Docs available at: http://127.0.0.1:8000/docs" -ForegroundColor Cyan
fastapi run app/main.py
