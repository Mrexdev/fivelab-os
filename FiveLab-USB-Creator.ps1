$ErrorActionPreference = 'Stop'
$ProgressPreference = 'SilentlyContinue'

$Repo = 'Mrexdev/fivelab-os'
$Headers = @{
    'User-Agent' = 'FiveLab-USB-Creator'
    'Accept'     = 'application/vnd.github+json'
}
$WorkDir = Join-Path $env:USERPROFILE 'Downloads\FiveLab-USB-Creator'
New-Item -ItemType Directory -Force -Path $WorkDir | Out-Null

function Download-File {
    param([string]$Url, [string]$Path)
    Write-Host "Téléchargement : $(Split-Path $Path -Leaf)" -ForegroundColor Cyan
    Invoke-WebRequest -Uri $Url -Headers $Headers -OutFile $Path
    if (!(Test-Path $Path) -or (Get-Item $Path).Length -eq 0) {
        throw "Le téléchargement a échoué : $Url"
    }
}

try {
    Write-Host ''
    Write-Host '=========================================' -ForegroundColor Magenta
    Write-Host '        FiveLab OS - USB Creator' -ForegroundColor Magenta
    Write-Host '=========================================' -ForegroundColor Magenta
    Write-Host ''

    $releaseUrl = "https://api.github.com/repos/$Repo/releases/latest"
    $release = Invoke-RestMethod -Uri $releaseUrl -Headers $Headers
    if (!$release.assets) { throw 'La dernière publication ne contient aucun fichier.' }

    $parts = @($release.assets |
        Where-Object { $_.name -match '^FiveLab-OS\.iso\.part\d{3}$' } |
        Sort-Object name)
    $checksumAsset = $release.assets | Where-Object { $_.name -eq 'SHA256SUMS' } | Select-Object -First 1

    if ($parts.Count -eq 0 -or !$checksumAsset) {
        throw 'Aucune ISO FiveLab OS complète n’est disponible dans la dernière publication.'
    }

    $downloadDir = Join-Path $WorkDir 'download'
    New-Item -ItemType Directory -Force -Path $downloadDir | Out-Null

    $partPaths = @()
    foreach ($asset in $parts) {
        $partPath = Join-Path $downloadDir $asset.name
        Download-File -Url $asset.browser_download_url -Path $partPath
        $partPaths += $partPath
    }

    $checksumPath = Join-Path $downloadDir 'SHA256SUMS'
    Download-File -Url $checksumAsset.browser_download_url -Path $checksumPath

    $isoPath = Join-Path $WorkDir 'FiveLab-OS.iso'
    if (Test-Path $isoPath) { Remove-Item $isoPath -Force }

    Write-Host ''
    Write-Host 'Assemblage de l’image FiveLab OS...' -ForegroundColor Cyan
    $destination = [System.IO.File]::Open(
        $isoPath,
        [System.IO.FileMode]::CreateNew,
        [System.IO.FileAccess]::Write,
        [System.IO.FileShare]::None
    )
    try {
        foreach ($partPath in $partPaths) {
            $source = [System.IO.File]::OpenRead($partPath)
            try { $source.CopyTo($destination, 4MB) }
            finally { $source.Dispose() }
        }
    }
    finally { $destination.Dispose() }

    $line = Get-Content $checksumPath |
        Where-Object { $_ -match '^([A-Fa-f0-9]{64})\s+\*?FiveLab-OS\.iso$' } |
        Select-Object -First 1
    if (!$line) { throw 'Le fichier SHA256SUMS ne contient pas le checksum attendu.' }

    $expectedHash = $line.Substring(0, 64).ToLowerInvariant()
    $actualHash = (Get-FileHash -Path $isoPath -Algorithm SHA256).Hash.ToLowerInvariant()
    if ($actualHash -ne $expectedHash) {
        Remove-Item $isoPath -Force
        throw 'La vérification SHA-256 a échoué. L’image a été supprimée.'
    }

    Write-Host 'Vérification SHA-256 réussie.' -ForegroundColor Green

    Write-Host 'Récupération de Rufus (version portable officielle)...' -ForegroundColor Cyan
    $rufusRelease = Invoke-RestMethod -Uri 'https://api.github.com/repos/pbatard/rufus/releases/latest' -Headers $Headers
    $rufusAsset = $rufusRelease.assets |
        Where-Object { $_.name -match '^rufus-[0-9.]+p\.exe$' } |
        Select-Object -First 1

    if (!$rufusAsset) { throw 'Impossible de trouver la version portable officielle de Rufus.' }

    $rufusPath = Join-Path $WorkDir $rufusAsset.name
    Download-File -Url $rufusAsset.browser_download_url -Path $rufusPath

    Write-Host ''
    Write-Host 'FiveLab OS est téléchargé et vérifié.' -ForegroundColor Green
    Write-Host "Image : $isoPath" -ForegroundColor White
    Write-Host ''
    Write-Host 'Dans Rufus :' -ForegroundColor Yellow
    Write-Host '1. Vérifie que le périphérique choisi est bien ta clé USB.'
    Write-Host '2. Clique sur SELECTION et choisis FiveLab-OS.iso.'
    Write-Host '3. Clique sur DEMARRER pour préparer la clé.'
    Write-Host ''
    Write-Host 'ATTENTION : Rufus effacera entièrement la clé USB sélectionnée.' -ForegroundColor Red
    Write-Host 'Ne sélectionne jamais ton SSD Windows ou ton SSD de données.' -ForegroundColor Red
    Write-Host ''

    Start-Process -FilePath $rufusPath
    Write-Host 'Rufus a été ouvert. L’image reste dans ton dossier Téléchargements.' -ForegroundColor Green
}
catch {
    Write-Host ''
    Write-Host "ERREUR : $($_.Exception.Message)" -ForegroundColor Red
    Write-Host 'Vérifie ta connexion Internet et réessaie lorsque la dernière ISO sera publiée.'
    exit 1
}
