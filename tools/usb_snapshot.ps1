# Read-only enumeration: stores PnP identifiers locally, may contain serials.
param([Parameter(Mandatory=$true)][string]$OutFile)
$ErrorActionPreference = 'Stop'
$full = [System.IO.Path]::GetFullPath($OutFile)
$parent = [System.IO.Path]::GetDirectoryName($full)
New-Item -ItemType Directory -Force -Path $parent | Out-Null
$devices = @(Get-PnpDevice -PresentOnly | Where-Object { $_.InstanceId -like 'USB\*' -or $_.InstanceId -like 'HID\*' } | Select-Object Class,FriendlyName,Status,InstanceId)
ConvertTo-Json -InputObject $devices -Depth 3 | Set-Content -Encoding UTF8 -Path $full
Write-Output "Saved $($devices.Count) USB/HID entries locally. Do not publish raw snapshots."
