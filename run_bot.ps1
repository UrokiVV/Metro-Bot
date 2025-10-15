# PowerShell script to run the bot
Write-Host "Starting Metro Bot..." -ForegroundColor Green

# Activate virtual environment
& ".venv\Scripts\Activate.ps1"

# Check if activation was successful
if ($LASTEXITCODE -eq 0) {
    Write-Host "Virtual environment activated successfully" -ForegroundColor Green
    
    # Install dependencies if needed
    Write-Host "Checking dependencies..." -ForegroundColor Yellow
    pip install -r requirements.txt --quiet
    
    # Start the bot
    Write-Host "Starting bot..." -ForegroundColor Green
    python metro_bot.py
} else {
    Write-Host "Failed to activate virtual environment" -ForegroundColor Red
    Write-Host "Please run: .venv\Scripts\Activate.ps1" -ForegroundColor Yellow
}
