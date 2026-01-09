# FitGenius Startup Script
Write-Host "🚀 Starting FitGenius Application..." -ForegroundColor Cyan
Write-Host ""

# Check if in correct directory
if (!(Test-Path "backend\app.py")) {
    Write-Host "❌ Error: Please run this script from the Sport directory" -ForegroundColor Red
    exit 1
}

# Check if Neo4j is accessible
Write-Host "🔍 Checking Neo4j connection..." -ForegroundColor Yellow
try {
    $result = Test-NetConnection -ComputerName localhost -Port 7687 -WarningAction SilentlyContinue
    if ($result.TcpTestSucceeded) {
        Write-Host "✅ Neo4j is running" -ForegroundColor Green
    } else {
        Write-Host "⚠️  Warning: Neo4j might not be running on port 7687" -ForegroundColor Yellow
        Write-Host "   Please start Neo4j before using the application" -ForegroundColor Yellow
    }
} catch {
    Write-Host "⚠️  Could not check Neo4j status" -ForegroundColor Yellow
}

Write-Host ""

# Check if exercises are imported
Write-Host "📚 Database Setup..." -ForegroundColor Yellow
$response = Read-Host "Have you imported exercises to Neo4j? (y/n)"
if ($response -eq "n") {
    Write-Host "   Running import script..." -ForegroundColor Cyan
    python import_exercises.py
    if ($LASTEXITCODE -eq 0) {
        Write-Host "✅ Exercises imported successfully" -ForegroundColor Green
    } else {
        Write-Host "❌ Import failed. Please check your Neo4j connection" -ForegroundColor Red
        exit 1
    }
}

Write-Host ""
Write-Host "🌐 Starting Flask Server..." -ForegroundColor Cyan
Write-Host "   Server will run on: http://localhost:5000" -ForegroundColor Green
Write-Host "   Press CTRL+C to stop the server" -ForegroundColor Yellow
Write-Host ""

# Start the Flask app
cd backend
python app.py
