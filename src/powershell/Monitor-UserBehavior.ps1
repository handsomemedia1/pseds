<#
.SYNOPSIS
    PSEDS User Behavior Monitoring Script

.DESCRIPTION
    Monitors user behavior patterns including active windows, file access,
    network connections, system resource usage, and cognitive load indicators.

.NOTES
    Requires PowerShell 5.1 or higher
    Must be run with appropriate permissions for system monitoring
#>

[CmdletBinding()]
param(
    [Parameter()]
    [int]$IntervalSeconds = 5,
    
    [Parameter()]
    [string]$ApiEndpoint = "http://127.0.0.1:5000",
    
    [Parameter()]
    [string]$UserId = $env:USERNAME,
    
    [Parameter()]
    [string]$LogPath = "$PSScriptRoot\..\..\data\logs\behavior_log.json"
)

# Ensure log directory exists and is writable. If it isn't, fall back to per-user AppData logs.
$logDir = Split-Path -Path $LogPath -Parent
try {
    if (-not (Test-Path $logDir)) {
        New-Item -ItemType Directory -Path $logDir -Force | Out-Null
    }

    # Quick write test to ensure we have permission
    $testFile = Join-Path $logDir ([System.Guid]::NewGuid().ToString() + '.tmp')
    "" | Out-File -FilePath $testFile -Encoding UTF8 -ErrorAction Stop
    Remove-Item -Path $testFile -Force -ErrorAction SilentlyContinue
}
catch {
    Write-Warning "Cannot write to $logDir. Falling back to user AppData logs folder. Error: $_"
    $logDir = Join-Path $env:LOCALAPPDATA 'PSEDS\logs'
    if (-not (Test-Path $logDir)) { New-Item -ItemType Directory -Path $logDir -Force | Out-Null }
    $LogPath = Join-Path $logDir (Split-Path -Path $LogPath -Leaf)
}

function Get-ActiveWindowInfo {
    <#
    .SYNOPSIS
        Get information about the currently active window
    #>
    try {
        Add-Type @"
            using System;
            using System.Runtime.InteropServices;
            using System.Text;
            public class User32 {
                [DllImport("user32.dll")]
                public static extern IntPtr GetForegroundWindow();
                
                [DllImport("user32.dll")]
                public static extern int GetWindowText(IntPtr hWnd, StringBuilder text, int count);
                
                [DllImport("user32.dll")]
                public static extern uint GetWindowThreadProcessId(IntPtr hWnd, out uint lpdwProcessId);
            }
"@
        $hwnd = [User32]::GetForegroundWindow()
        $title = New-Object System.Text.StringBuilder 256
        [void][User32]::GetWindowText($hwnd, $title, 256)
        
        $processId = 0
        [User32]::GetWindowThreadProcessId($hwnd, [ref]$processId) | Out-Null
        $process = Get-Process -Id $processId -ErrorAction SilentlyContinue
        
        return @{
            WindowTitle = $title.ToString()
            ProcessName = $process.Name
            ProcessId = $processId
        }
    }
    catch {
        Write-Warning "Failed to get active window info: $_"
        return @{
            WindowTitle = "Unknown"
            ProcessName = "Unknown"
            ProcessId = 0
        }
    }
}

function Get-SystemResourceUsage {
    <#
    .SYNOPSIS
        Get current system resource usage
    #>
    $cpuUsage = (Get-Counter '\Processor(_Total)\% Processor Time' -ErrorAction SilentlyContinue).CounterSamples.CookedValue
    $memoryUsage = (Get-Counter '\Memory\% Committed Bytes In Use' -ErrorAction SilentlyContinue).CounterSamples.CookedValue
    
    return @{
        CpuUsage = [math]::Round($cpuUsage, 2)
        MemoryUsage = [math]::Round($memoryUsage, 2)
    }
}

function Get-NetworkConnections {
    <#
    .SYNOPSIS
        Get active network connections
    #>
    $connections = Get-NetTCPConnection -State Established -ErrorAction SilentlyContinue | 
        Where-Object { $_.RemoteAddress -ne '127.0.0.1' -and $_.RemoteAddress -ne '::1' } |
        Select-Object -First 10 LocalAddress, LocalPort, RemoteAddress, RemotePort, State, OwningProcess
    
    $connectionInfo = @()
    foreach ($conn in $connections) {
        $process = Get-Process -Id $conn.OwningProcess -ErrorAction SilentlyContinue
        $connectionInfo += @{
            LocalAddress = $conn.LocalAddress
            RemoteAddress = $conn.RemoteAddress
            RemotePort = $conn.RemotePort
            Process = $process.Name
            State = $conn.State
        }
    }
    
    return $connectionInfo
}

function Get-RecentFileAccess {
    <#
    .SYNOPSIS
        Get recently accessed files (from Windows recent files)
    #>
    $recentPath = [Environment]::GetFolderPath('Recent')
    $recentFiles = Get-ChildItem -Path $recentPath -ErrorAction SilentlyContinue |
        Sort-Object LastWriteTime -Descending |
        Select-Object -First 5 Name, LastWriteTime
    
    return $recentFiles | ForEach-Object {
        @{
            FileName = $_.Name
            AccessTime = $_.LastWriteTime.ToString("yyyy-MM-ddTHH:mm:ss")
        }
    }
}

function Get-RunningApplications {
    <#
    .SYNOPSIS
        Get list of running applications
    #>
    $apps = Get-Process | 
        Where-Object { $_.MainWindowTitle -ne "" } |
        Select-Object -First 15 Name, Id, MainWindowTitle, StartTime
    
    return $apps | ForEach-Object {
        @{
            Name = $_.Name
            ProcessId = $_.Id
            WindowTitle = $_.MainWindowTitle
            StartTime = if ($_.StartTime) { $_.StartTime.ToString("yyyy-MM-ddTHH:mm:ss") } else { "Unknown" }
        }
    }
}

function Get-ClipboardActivity {
    <#
    .SYNOPSIS
        Check if clipboard contains text (without revealing content)
    #>
    try {
        Add-Type -AssemblyName System.Windows.Forms
        $hasText = [System.Windows.Forms.Clipboard]::ContainsText()
        $hasImage = [System.Windows.Forms.Clipboard]::ContainsImage()
        
        return @{
            HasText = $hasText
            HasImage = $hasImage
            HasContent = ($hasText -or $hasImage)
        }
    }
    catch {
        return @{
            HasText = $false
            HasImage = $false
            HasContent = $false
        }
    }
}

function Calculate-CognitiveLoad {
    <#
    .SYNOPSIS
        Estimate cognitive load based on system activity
    #>
    param(
        [int]$ActiveWindowCount,
        [double]$CpuUsage,
        [int]$NetworkConnectionCount
    )
    
    # Simple heuristic for cognitive load
    # High window count + high CPU + many connections = high cognitive load
    $loadScore = 0
    
    # Window count contribution (0-40 points)
    $loadScore += [math]::Min($ActiveWindowCount * 4, 40)
    
    # CPU usage contribution (0-30 points)
    $loadScore += [math]::Min($CpuUsage * 0.3, 30)
    
    # Network connection contribution (0-30 points)
    $loadScore += [math]::Min($NetworkConnectionCount * 3, 30)
    
    return [math]::Round($loadScore, 2)
}

function Send-BehaviorData {
    <#
    .SYNOPSIS
        Send behavior data to PSEDS API
    #>
    param(
        [Parameter(Mandatory)]
        [hashtable]$BehaviorData,
        
        [Parameter(Mandatory)]
        [string]$ApiEndpoint
    )
    
    try {
        $jsonData = $BehaviorData | ConvertTo-Json -Depth 10
        
        # Try to send to API
        $response = Invoke-RestMethod -Uri "$ApiEndpoint/behavior/log" `
            -Method Post `
            -Body $jsonData `
            -ContentType "application/json" `
            -TimeoutSec 5 `
            -ErrorAction Stop
        
        Write-Verbose "Data sent to API successfully"
        return $true
    }
    catch {
        Write-Warning "Failed to send data to API: $_"
        return $false
    }
}

function Write-BehaviorLog {
    <#
    .SYNOPSIS
        Write behavior data to local log file
    #>
    param(
        [Parameter(Mandatory)]
        [hashtable]$BehaviorData,
        
        [Parameter(Mandatory)]
        [string]$LogPath
    )
    
    try {
        # Read existing log
        $logEntries = @()
        if (Test-Path $LogPath) {
            $logContent = Get-Content -Path $LogPath -Raw -ErrorAction SilentlyContinue
            if ($logContent) {
                $logEntries = $logContent | ConvertFrom-Json
            }
        }
        
        # Add new entry
        $logEntries += $BehaviorData
        
        # Keep only last 1000 entries
        if ($logEntries.Count -gt 1000) {
            $logEntries = $logEntries | Select-Object -Last 1000
        }
        
        # Write back to file
        $logEntries | ConvertTo-Json -Depth 10 | Set-Content -Path $LogPath -Force
        
        Write-Verbose "Data logged to file successfully"
    }
    catch {
        Write-Warning "Failed to write to log file: $_"
    }
}

# Main monitoring loop
Write-Host "╔═══════════════════════════════════════════════════════════╗" -ForegroundColor Cyan
Write-Host "║  PSEDS User Behavior Monitor                              ║" -ForegroundColor Cyan
Write-Host "╠═══════════════════════════════════════════════════════════╣" -ForegroundColor Cyan
Write-Host "║  User ID: $($UserId.PadRight(47)) ║" -ForegroundColor Cyan
Write-Host "║  Interval: $($IntervalSeconds)s" + " " * (47 - $IntervalSeconds.ToString().Length) + "║" -ForegroundColor Cyan
Write-Host "║  API: $($ApiEndpoint.PadRight(51)) ║" -ForegroundColor Cyan
Write-Host "╚═══════════════════════════════════════════════════════════╝" -ForegroundColor Cyan
Write-Host ""
Write-Host "Monitoring started. Press Ctrl+C to stop..." -ForegroundColor Yellow
Write-Host ""

$monitoringStartTime = Get-Date

while ($true) {
    try {
        # Collect behavior data
        $timestamp = Get-Date -Format "yyyy-MM-ddTHH:mm:ss"
        $activeWindow = Get-ActiveWindowInfo
        $resources = Get-SystemResourceUsage
        $networkConnections = Get-NetworkConnections
        $recentFiles = Get-RecentFileAccess
        $runningApps = Get-RunningApplications
        $clipboardActivity = Get-ClipboardActivity
        
        # Calculate cognitive load
        $cognitiveLoad = Calculate-CognitiveLoad -ActiveWindowCount $runningApps.Count `
            -CpuUsage $resources.CpuUsage `
            -NetworkConnectionCount $networkConnections.Count
        
        # Build behavior data object
        $behaviorData = @{
            UserId = $UserId
            Timestamp = $timestamp
            ActiveWindow = $activeWindow
            SystemResources = $resources
            NetworkConnections = $networkConnections
            RecentFileAccess = $recentFiles
            RunningApplications = $runningApps
            ClipboardActivity = $clipboardActivity
            CognitiveLoad = $cognitiveLoad
            Hour = (Get-Date).Hour
            DayOfWeek = (Get-Date).DayOfWeek.ToString()
            ActiveWindowCount = $runningApps.Count
        }
        
        # Display summary
        $runtime = (Get-Date) - $monitoringStartTime
        Write-Host "[$timestamp] " -NoNewline -ForegroundColor Gray
        Write-Host "CPU: $($resources.CpuUsage)% | " -NoNewline -ForegroundColor Green
        Write-Host "Mem: $($resources.MemoryUsage)% | " -NoNewline -ForegroundColor Green
        Write-Host "Apps: $($runningApps.Count) | " -NoNewline -ForegroundColor Yellow
        Write-Host "Load: $cognitiveLoad | " -NoNewline -ForegroundColor $(if ($cognitiveLoad -gt 70) { "Red" } else { "Cyan" })
        Write-Host "Active: $($activeWindow.ProcessName)" -ForegroundColor Magenta
        
        # Send to API (if available) and log locally
        $apiSent = Send-BehaviorData -BehaviorData $behaviorData -ApiEndpoint $ApiEndpoint
        Write-BehaviorLog -BehaviorData $behaviorData -LogPath $LogPath
        
        # Sleep until next interval
        Start-Sleep -Seconds $IntervalSeconds
    }
    catch {
        Write-Error "Error in monitoring loop: $_"
        Start-Sleep -Seconds $IntervalSeconds
    }
}

