$ErrorActionPreference = "Continue"

$ProjectDir = Split-Path -Parent $MyInvocation.MyCommand.Path
$AppFile = Join-Path $ProjectDir "visualisation_streamlit.py"
$LogDir = Join-Path $ProjectDir "logs"
$LogFile = Join-Path $LogDir "streamlit_8503.log"
$Url = "http://localhost:8503/"

$mutex = New-Object System.Threading.Mutex($false, "Global\VisualisationFinanceStreamlit8503")
if (-not $mutex.WaitOne(0, $false)) {
    exit
}

if (-not (Test-Path $LogDir)) {
    New-Item -ItemType Directory -Path $LogDir | Out-Null
}

Set-Location $ProjectDir

function Test-App {
    try {
        $response = Invoke-WebRequest -Uri $Url -UseBasicParsing -TimeoutSec 5
        return $response.StatusCode -eq 200
    }
    catch {
        return $false
    }
}

while ($true) {
    if (Test-App) {
        Start-Sleep -Seconds 30
        continue
    }

    $timestamp = Get-Date -Format "yyyy-MM-dd HH:mm:ss"
    Add-Content -Path $LogFile -Value "[$timestamp] Starting Streamlit on $Url"

    python -m streamlit run $AppFile --server.port 8503 --server.address localhost --browser.gatherUsageStats false *>> $LogFile

    $timestamp = Get-Date -Format "yyyy-MM-dd HH:mm:ss"
    Add-Content -Path $LogFile -Value "[$timestamp] Streamlit stopped. Restarting in 5 seconds..."
    Start-Sleep -Seconds 5
}
