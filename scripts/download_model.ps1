$ErrorActionPreference = "Stop"

$RepositoryRoot = Split-Path -Parent $PSScriptRoot
$ModelDirectory = Join-Path $RepositoryRoot "models"
$ModelPath = Join-Path $ModelDirectory "hand_landmarker.task"
$TemporaryPath = "$ModelPath.download"
$ModelUrl = "https://storage.googleapis.com/mediapipe-models/hand_landmarker/hand_landmarker/float16/1/hand_landmarker.task"
$ExpectedSha256 = "fbc2a30080c3c557093b5ddfc334698132eb341044ccee322ccf8bcf3607cde1"

New-Item -ItemType Directory -Force -Path $ModelDirectory | Out-Null

Write-Host "Downloading the official MediaPipe Hand Landmarker model..."
Invoke-WebRequest -Uri $ModelUrl -OutFile $TemporaryPath

$ActualSha256 = (Get-FileHash -Path $TemporaryPath -Algorithm SHA256).Hash.ToLowerInvariant()
if ($ActualSha256 -ne $ExpectedSha256) {
    Remove-Item -Force $TemporaryPath
    throw "Model checksum mismatch. Expected $ExpectedSha256 but received $ActualSha256. The model was not installed."
}

Move-Item -Force $TemporaryPath $ModelPath
Write-Host "Model installed and checksum verified:"
Write-Host $ModelPath
