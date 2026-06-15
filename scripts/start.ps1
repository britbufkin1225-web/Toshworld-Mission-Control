$ErrorActionPreference = "Stop"
Set-Location (Split-Path -Parent $PSScriptRoot)

function Find-Python {
    $candidates = @(
        @{ Command = "py"; Arguments = @("-3") },
        @{ Command = "python"; Arguments = @() },
        @{ Command = "python3"; Arguments = @() }
    )

    foreach ($candidate in $candidates) {
        if (Get-Command $candidate.Command -ErrorAction SilentlyContinue) {
            return $candidate
        }
    }

    throw @"
Python 3 was not found.

Install Python from https://www.python.org/downloads/windows/
During installation, enable "Add python.exe to PATH", then run START_TOSHWORLD.bat again.
"@
}

function Invoke-Python {
    param(
        [Parameter(Mandatory = $true)]
        [string[]] $Arguments
    )

    & $script:Python.Command @($script:Python.Arguments) @Arguments
    if ($LASTEXITCODE -ne 0) {
        throw "Python command failed with exit code $LASTEXITCODE."
    }
}

function Test-PortAvailable {
    param([int] $Port)

    $listener = [System.Net.Sockets.TcpListener]::new(
        [System.Net.IPAddress]::Loopback,
        $Port
    )
    try {
        $listener.Start()
        return $true
    }
    catch {
        return $false
    }
    finally {
        $listener.Stop()
    }
}

$script:Python = Find-Python
$venvPython = Join-Path $PWD ".venv\Scripts\python.exe"

if (-not (Test-Path -LiteralPath $venvPython)) {
    Write-Host "[SETUP] Creating local Python environment..." -ForegroundColor Cyan
    Invoke-Python -Arguments @("-m", "venv", ".venv")
}

Write-Host "[SETUP] Checking dependencies..." -ForegroundColor Cyan
& $venvPython -c "import fastapi, sqlalchemy, uvicorn, multipart" 2>$null
if ($LASTEXITCODE -ne 0) {
    Write-Host "[SETUP] Installing dependencies. This happens once..." -ForegroundColor Cyan
    & $venvPython -m pip install -r requirements.txt
    if ($LASTEXITCODE -ne 0) {
        throw "Dependency installation failed. Check the internet connection and try again."
    }
}

$port = 8000
while (-not (Test-PortAvailable -Port $port)) {
    $port++
    if ($port -gt 8010) {
        throw "No available local port was found between 8000 and 8010."
    }
}

$url = "http://127.0.0.1:$port"
Write-Host ""
Write-Host "[ONLINE] Dashboard: $url" -ForegroundColor Green
Write-Host "[ONLINE] API docs: $url/docs" -ForegroundColor Green
Write-Host "[INFO] Keep this window open. Press Ctrl+C to stop the server." -ForegroundColor DarkGray
Write-Host ""

Start-Job -ScriptBlock {
    param($DashboardUrl)
    Start-Sleep -Seconds 2
    Start-Process $DashboardUrl
} -ArgumentList $url | Out-Null

& $venvPython -m uvicorn app.main:app --host 127.0.0.1 --port $port
if ($LASTEXITCODE -ne 0) {
    throw "The dashboard server stopped unexpectedly."
}

