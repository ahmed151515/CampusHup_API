param (
    [switch]$stop
)
if ($stop) {
    Write-Host "Stopping Backend and Frontend servers..." -ForegroundColor Yellow

    $ports = @(8000, 5173)
    foreach ($port in $ports) {
        $connections = Get-NetTCPConnection -LocalPort $port -State Listen -ErrorAction SilentlyContinue
        if ($connections) {
            foreach ($conn in $connections) {
                $pidToKill = $conn.OwningProcess
                if ($pidToKill) {
                    $proc = Get-Process -Id $pidToKill -ErrorAction SilentlyContinue
                    if ($proc) {
                        Write-Host "Killing process $($proc.ProcessName) (PID: $pidToKill) on port $port" -ForegroundColor Red
                        Stop-Process -Id $pidToKill -Force
                    }
                }
            }
        }
    }
    Write-Host "Servers stopped." -ForegroundColor Green
} else {
    Write-Host "Starting Backend and Frontend servers..." -ForegroundColor Cyan

    # Start backend in a new window
    Write-Host "Starting Django Backend on port 8000..."
    Start-Process -FilePath "powershell.exe" -ArgumentList "-NoExit -Command `"cd backend; uv run python manage.py runserver`""

    # Start frontend in a new window
    Write-Host "Starting Vue Frontend on port 5173..."
    Start-Process -FilePath "powershell.exe" -ArgumentList "-NoExit -Command `"cd frontend; npm run dev`""

    Write-Host "Servers are starting in separate windows. Run '.\run.ps1 -stop' to stop them." -ForegroundColor Green
}
