<#
.SYNOPSIS
    PSEDS Security Context Analyzer

.DESCRIPTION
    Analyzes security context including privilege escalation attempts,
    screen sharing detection, suspicious network activity, and unusual file access patterns.

.NOTES
    Requires PowerShell 5.1 or higher and administrator privileges for full functionality
#>

[CmdletBinding()]
param(
    [Parameter()]
    [int]$IntervalSeconds = 10,
    
    [Parameter()]
    [string]$ApiEndpoint = "http://127.0.0.1:5000",
    
    [Parameter()]
    [string]$UserId = $env:USERNAME,
    
    [Parameter()]
    [string]$LogPath = "$PSScriptRoot\..\..\data\logs\security_alerts.json"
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

# Track baseline for anomaly detection
$script:baselineData = @{
    NormalProcesses = @()
    NormalNetworkPorts = @()
    NormalFileAccessPatterns = @()
}

function Test-PrivilegeEscalation {
    <#
    .SYNOPSIS
        Detect privilege escalation attempts
    #>
    $alerts = @()
    
    try {
        # Check for UAC prompt processes
        $uacProcesses = Get-Process -Name "consent", "credentialuienroll" -ErrorAction SilentlyContinue
        if ($uacProcesses) {
            $alerts += @{
                Type = "UAC_PROMPT"
                Severity = "MEDIUM"
                Message = "UAC elevation prompt detected"
                ProcessCount = $uacProcesses.Count
            }
        }
        
        # Check for suspicious privilege-related processes
        $suspiciousProcesses = Get-Process | Where-Object {
            $_.ProcessName -match "psexec|mimikatz|procdump|pwdump|gsecdump"
        }
        
        if ($suspiciousProcesses) {
            $alerts += @{
                Type = "SUSPICIOUS_PROCESS"
                Severity = "HIGH"
                Message = "Suspicious privilege-related process detected"
                Processes = $suspiciousProcesses.ProcessName
            }
        }
        
        # Check for unexpected RunAs usage
        $runAsProcesses = Get-WmiObject Win32_Process | 
            Where-Object { $_.CommandLine -like "*runas*" -or $_.CommandLine -like "*elevation*" }
        
        if ($runAsProcesses) {
            $alerts += @{
                Type = "RUNAS_DETECTED"
                Severity = "MEDIUM"
                Message = "RunAs command execution detected"
                Count = $runAsProcesses.Count
            }
        }
    }
    catch {
        Write-Warning "Error checking privilege escalation: $_"
    }
    
    return $alerts
}

function Test-ScreenSharingActivity {
    <#
    .SYNOPSIS
        Detect screen sharing applications
    #>
    $alerts = @()
    
    $screenShareApps = @(
        "teams", "zoom", "webexmta", "gotomeeting", 
        "teamviewer", "anydesk", "chrome_remote", "mstsc",
        "vnc", "LogMeIn"
    )
    
    try {
        $runningShareApps = Get-Process | Where-Object {
            $app = $_.ProcessName
            $screenShareApps | Where-Object { $app -like "*$_*" }
        }
        
        if ($runningShareApps) {
            $alerts += @{
                Type = "SCREEN_SHARING_ACTIVE"
                Severity = "MEDIUM"
                Message = "Screen sharing application detected"
                Applications = $runningShareApps.ProcessName | Select-Object -Unique
            }
        }
        
        # Check for remote desktop connections
        $rdpSessions = qwinsta 2>$null | Select-String "rdp"
        if ($rdpSessions) {
            $alerts += @{
                Type = "RDP_SESSION_ACTIVE"
                Severity = "HIGH"
                Message = "Active RDP session detected"
                SessionCount = $rdpSessions.Count
            }
        }
    }
    catch {
        Write-Warning "Error checking screen sharing: $_"
    }
    
    return $alerts
}

function Test-SuspiciousNetworkActivity {
    <#
    .SYNOPSIS
        Detect suspicious network connections
    #>
    $alerts = @()
    
    try {
        # Get established connections
        $connections = Get-NetTCPConnection -State Established -ErrorAction SilentlyContinue
        
        # Check for connections to suspicious ports
        $suspiciousPorts = @(4444, 5555, 6666, 7777, 8888, 31337, 12345)
        $suspiciousConnections = $connections | Where-Object {
            $suspiciousPorts -contains $_.RemotePort
        }
        
        if ($suspiciousConnections) {
            $alerts += @{
                Type = "SUSPICIOUS_PORT"
                Severity = "HIGH"
                Message = "Connection to suspicious port detected"
                Ports = $suspiciousConnections.RemotePort | Select-Object -Unique
                Count = $suspiciousConnections.Count
            }
        }
        
        # Check for unusual connection count
        $connectionsByProcess = $connections | Group-Object OwningProcess
        $highConnectionProcesses = $connectionsByProcess | Where-Object { $_.Count -gt 20 }
        
        if ($highConnectionProcesses) {
            foreach ($proc in $highConnectionProcesses) {
                $process = Get-Process -Id $proc.Name -ErrorAction SilentlyContinue
                if ($process) {
                    $alerts += @{
                        Type = "HIGH_CONNECTION_COUNT"
                        Severity = "MEDIUM"
                        Message = "Process with unusually high connection count"
                        Process = $process.ProcessName
                        ConnectionCount = $proc.Count
                    }
                }
            }
        }
        
        # Check for connections to non-standard HTTP/HTTPS ports
        $webConnections = $connections | Where-Object {
            $_.RemotePort -notin @(80, 443) -and
            $_.RemotePort -gt 1024 -and
            $_.RemotePort -lt 65535
        }
        
        if ($webConnections.Count -gt 50) {
            $alerts += @{
                Type = "UNUSUAL_WEB_PORTS"
                Severity = "LOW"
                Message = "High number of connections to non-standard web ports"
                Count = $webConnections.Count
            }
        }
    }
    catch {
        Write-Warning "Error checking network activity: $_"
    }
    
    return $alerts
}

function Test-UnusualFileAccess {
    <#
    .SYNOPSIS
        Detect unusual file access patterns
    #>
    $alerts = @()
    
    try {
        # Monitor sensitive directories
        $sensitivePaths = @(
            "$env:USERPROFILE\Documents",
            "$env:USERPROFILE\Downloads",
            "$env:APPDATA",
            "C:\Windows\System32"
        )
        
        foreach ($path in $sensitivePaths) {
            if (Test-Path $path) {
                # Check for recently modified files
                $recentFiles = Get-ChildItem -Path $path -Recurse -File -ErrorAction SilentlyContinue |
                    Where-Object { $_.LastWriteTime -gt (Get-Date).AddMinutes(-10) } |
                    Select-Object -First 20
                
                if ($recentFiles.Count -gt 10) {
                    $alerts += @{
                        Type = "HIGH_FILE_ACTIVITY"
                        Severity = "MEDIUM"
                        Message = "High file modification activity in sensitive directory"
                        Path = $path
                        FileCount = $recentFiles.Count
                    }
                }
                
                # Check for suspicious file extensions
                $suspiciousExtensions = @(".exe", ".dll", ".ps1", ".bat", ".cmd", ".vbs", ".scr")
                $suspiciousFiles = $recentFiles | Where-Object {
                    $suspiciousExtensions -contains $_.Extension
                }
                
                if ($suspiciousFiles) {
                    $alerts += @{
                        Type = "SUSPICIOUS_FILE_TYPES"
                        Severity = "HIGH"
                        Message = "Suspicious file types detected in sensitive directory"
                        Path = $path
                        FileCount = $suspiciousFiles.Count
                        Extensions = $suspiciousFiles.Extension | Select-Object -Unique
                    }
                }
            }
        }
    }
    catch {
        Write-Warning "Error checking file access: $_"
    }
    
    return $alerts
}

function Test-ClipboardSecurity {
    <#
    .SYNOPSIS
        Monitor clipboard for sensitive data patterns
    #>
    $alerts = @()
    
    try {
        Add-Type -AssemblyName System.Windows.Forms
        
        if ([System.Windows.Forms.Clipboard]::ContainsText()) {
            $clipboardText = [System.Windows.Forms.Clipboard]::GetText()
            
            # Check for potential credentials (without exposing actual content)
            $hasPassword = $clipboardText -match "password|passwd|pwd"
            $hasKey = $clipboardText -match "api[-_]?key|secret[-_]?key|access[-_]?token"
            $hasCard = $clipboardText -match "\d{4}[\s\-]?\d{4}[\s\-]?\d{4}[\s\-]?\d{4}"
            $hasSSN = $clipboardText -match "\d{3}-\d{2}-\d{4}"
            
            if ($hasPassword -or $hasKey -or $hasCard -or $hasSSN) {
                $alerts += @{
                    Type = "SENSITIVE_DATA_CLIPBOARD"
                    Severity = "MEDIUM"
                    Message = "Potential sensitive data detected in clipboard"
                    HasPassword = $hasPassword
                    HasKey = $hasKey
                    HasCard = $hasCard
                    HasSSN = $hasSSN
                }
            }
        }
    }
    catch {
        Write-Warning "Error checking clipboard: $_"
    }
    
    return $alerts
}

function Get-DeviceTrustStatus {
    <#
    .SYNOPSIS
        Check device trust status
    #>
    try {
        # Check if device is domain-joined
        $computerSystem = Get-WmiObject Win32_ComputerSystem
        $isDomainJoined = $computerSystem.PartOfDomain
        
        # Check BitLocker status
        $bitlockerStatus = $false
        try {
            $bitlockerVolumes = Get-BitLockerVolume -ErrorAction SilentlyContinue
            $bitlockerStatus = ($bitlockerVolumes | Where-Object { $_.ProtectionStatus -eq 'On' }).Count -gt 0
        }
        catch {
            # BitLocker cmdlets not available or error
        }
        
        # Check Windows Defender status
        $defenderStatus = $false
        try {
            $mpPreference = Get-MpPreference -ErrorAction SilentlyContinue
            $defenderStatus = -not $mpPreference.DisableRealtimeMonitoring
        }
        catch {
            # Defender cmdlets not available
        }
        
        return @{
            IsDomainJoined = $isDomainJoined
            BitLockerEnabled = $bitlockerStatus
            WindowsDefenderEnabled = $defenderStatus
            DeviceTrusted = ($isDomainJoined -and $bitlockerStatus -and $defenderStatus)
        }
    }
    catch {
        Write-Warning "Error checking device trust: $_"
        return @{
            DeviceTrusted = $false
            Error = $_.Exception.Message
        }
    }
}

function Send-SecurityAlert {
    <#
    .SYNOPSIS
        Send security alert to PSEDS API
    #>
    param(
        [Parameter(Mandatory)]
        [hashtable]$AlertData,
        
        [Parameter(Mandatory)]
        [string]$ApiEndpoint
    )
    
    try {
        $jsonData = $AlertData | ConvertTo-Json -Depth 10
        
        $response = Invoke-RestMethod -Uri "$ApiEndpoint/security/alert" `
            -Method Post `
            -Body $jsonData `
            -ContentType "application/json" `
            -TimeoutSec 5 `
            -ErrorAction Stop
        
        Write-Verbose "Alert sent to API successfully"
        return $true
    }
    catch {
        Write-Warning "Failed to send alert to API: $_"
        return $false
    }
}

function Write-SecurityLog {
    <#
    .SYNOPSIS
        Write security data to local log file
    #>
    param(
        [Parameter(Mandatory)]
        [hashtable]$SecurityData,
        
        [Parameter(Mandatory)]
        [string]$LogPath
    )
    
    try {
        $logEntries = @()
        if (Test-Path $LogPath) {
            $logContent = Get-Content -Path $LogPath -Raw -ErrorAction SilentlyContinue
            if ($logContent) {
                $logEntries = $logContent | ConvertFrom-Json
            }
        }
        
        $logEntries += $SecurityData
        
        # Keep only last 500 entries
        if ($logEntries.Count -gt 500) {
            $logEntries = $logEntries | Select-Object -Last 500
        }
        
        $logEntries | ConvertTo-Json -Depth 10 | Set-Content -Path $LogPath -Force
        Write-Verbose "Security data logged successfully"
    }
    catch {
        Write-Warning "Failed to write security log: $_"
    }
}

# Main analysis loop
Write-Host "╔═══════════════════════════════════════════════════════════╗" -ForegroundColor Red
Write-Host "║  PSEDS Security Context Analyzer                          ║" -ForegroundColor Red
Write-Host "╠═══════════════════════════════════════════════════════════╣" -ForegroundColor Red
Write-Host "║  User ID: $($UserId.PadRight(47)) ║" -ForegroundColor Red
Write-Host "║  Interval: $($IntervalSeconds)s" + " " * (46 - $IntervalSeconds.ToString().Length) + "║" -ForegroundColor Red
Write-Host "╚═══════════════════════════════════════════════════════════╝" -ForegroundColor Red
Write-Host ""
Write-Host "Security monitoring started. Press Ctrl+C to stop..." -ForegroundColor Yellow
Write-Host ""

$analysisStartTime = Get-Date

while ($true) {
    try {
        $timestamp = Get-Date -Format "yyyy-MM-ddTHH:mm:ss"
        
        # Run security checks
        $privilegeAlerts = Test-PrivilegeEscalation
        $screenShareAlerts = Test-ScreenSharingActivity
        $networkAlerts = Test-SuspiciousNetworkActivity
        $fileAccessAlerts = Test-UnusualFileAccess
        $clipboardAlerts = Test-ClipboardSecurity
        $deviceTrust = Get-DeviceTrustStatus
        
        # Combine all alerts
        $allAlerts = @()
        $allAlerts += $privilegeAlerts
        $allAlerts += $screenShareAlerts
        $allAlerts += $networkAlerts
        $allAlerts += $fileAccessAlerts
        $allAlerts += $clipboardAlerts
        
        # Build security context data
        $securityData = @{
            UserId = $UserId
            Timestamp = $timestamp
            DeviceTrust = $deviceTrust
            AlertCount = $allAlerts.Count
            Alerts = $allAlerts
            Severity = if ($allAlerts | Where-Object { $_.Severity -eq "HIGH" }) { "HIGH" } 
                      elseif ($allAlerts | Where-Object { $_.Severity -eq "MEDIUM" }) { "MEDIUM" }
                      else { "LOW" }
        }
        
        # Display summary
        $severityColor = switch ($securityData.Severity) {
            "HIGH" { "Red" }
            "MEDIUM" { "Yellow" }
            default { "Green" }
        }
        
        Write-Host "[$timestamp] " -NoNewline -ForegroundColor Gray
        Write-Host "Alerts: $($allAlerts.Count) | " -NoNewline -ForegroundColor $severityColor
        Write-Host "Severity: $($securityData.Severity) | " -NoNewline -ForegroundColor $severityColor
        Write-Host "Device Trust: " -NoNewline -ForegroundColor Cyan
        Write-Host "$($deviceTrust.DeviceTrusted)" -ForegroundColor $(if ($deviceTrust.DeviceTrusted) { "Green" } else { "Yellow" })
        
        # Display alerts
        if ($allAlerts.Count -gt 0) {
            foreach ($alert in $allAlerts) {
                $alertColor = switch ($alert.Severity) {
                    "HIGH" { "Red" }
                    "MEDIUM" { "Yellow" }
                    default { "Cyan" }
                }
                Write-Host "  ⚠ [$($alert.Type)] $($alert.Message)" -ForegroundColor $alertColor
            }
        }
        
        # Send to API and log locally
        if ($allAlerts.Count -gt 0) {
            Send-SecurityAlert -AlertData $securityData -ApiEndpoint $ApiEndpoint
        }
        Write-SecurityLog -SecurityData $securityData -LogPath $LogPath
        
        # Sleep until next interval
        Start-Sleep -Seconds $IntervalSeconds
    }
    catch {
        Write-Error "Error in analysis loop: $_"
        Start-Sleep -Seconds $IntervalSeconds
    }
}

