# FiveLab OS Live USB Creator
# Windows PowerShell 5.1+; downloads the published Live ISO, verifies SHA-256,
# verifies Rufus' Authenticode signature, then opens Rufus and highlights the ISO in Explorer.
# It NEVER chooses or formats a USB disk automatically.
#requires -Version 5.1

Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'
$ProgressPreference = 'SilentlyContinue'

$Repo = 'Mrexdev/fivelab-os'
$UserAgent = 'FiveLab-USB-Creator/1.0'
$Headers = @{ 'User-Agent' = $UserAgent; 'Accept' = 'application/vnd.github+json' }
$WorkRoot = Join-Path ([Environment]::GetFolderPath('UserProfile')) 'Downloads\FiveLab-OS-USB'

function Write-Step([string]$Message) {
    Write-Host ([Environment]::NewLine + '==> ' + $Message) -ForegroundColor Cyan
}

function Get-RemoteFile {
    param(
        [Parameter(Mandatory=$true)][string]$Url,
        [Parameter(Mandatory=$true)][string]$Path,
        [long]$ExpectedBytes = 0
    )
    if (Test-Path -LiteralPath $Path) { Remove-Item -LiteralPath $Path -Force }
    Invoke-WebRequest -UseBasicParsing -Uri $Url -Headers $Headers -OutFile $Path
    if (!(Test-Path -LiteralPath $Path)) { throw "Téléchargement absent : $Path" }
    $actualBytes = (Get-Item -LiteralPath $Path).Length
    if ($actualBytes -le 0) { throw "Fichier téléchargé vide : $Path" }
    if ($ExpectedBytes -gt 0 -and $actualBytes -ne $ExpectedBytes) {
        Remove-Item -LiteralPath $Path -Force
        throw "Taille incorrecte pour $(Split-Path $Path -Leaf) : $actualBytes octets au lieu de $ExpectedBytes."
    }
}

function Join-IsoParts {
    param([string[]]$PartPaths, [string]$Destination)
    if (Test-Path -LiteralPath $Destination) { Remove-Item -LiteralPath $Destination -Force }
    $output = [System.IO.File]::Open($Destination, [System.IO.FileMode]::CreateNew, [System.IO.FileAccess]::Write, [System.IO.FileShare]::None)
    try {
        foreach ($part in $PartPaths) {
            $inputStream = [System.IO.File]::OpenRead($part)
            try { $inputStream.CopyTo($output, 8MB) }
            finally { $inputStream.Dispose() }
        }
        $output.Flush()
    }
    finally { $output.Dispose() }
}

try {
    Clear-Host
    Write-Host '==============================================' -ForegroundColor Magenta
    Write-Host '          FiveLab OS - USB Creator' -ForegroundColor Magenta
    Write-Host '==============================================' -ForegroundColor Magenta
    Write-Host 'Ce programme télécharge et vérifie FiveLab OS Live.' -ForegroundColor White
    Write-Host 'Il ne formate aucun disque et ne choisit pas ta clé USB.' -ForegroundColor Yellow

    New-Item -ItemType Directory -Force -Path $WorkRoot | Out-Null

    Write-Step 'Recherche de la dernière version FiveLab OS Live'
    $releaseUrl = "https://api.github.com/repos/$Repo/releases/latest"
    $release = Invoke-RestMethod -Uri $releaseUrl -Headers $Headers
    if (!$release -or !$release.assets) { throw 'Aucune publication FiveLab OS Live avec fichiers n’a été trouvée.' }
    if ($release.tag_name -notmatch '^fivelab-live-build-') {
        throw "La dernière publication ($($release.tag_name)) n’est pas une version FiveLab Live reconnue."
    }
    Write-Host "Version trouvée : $($release.name) [$($release.tag_name)]" -ForegroundColor Green

    $parts = @($release.assets | Where-Object { $_.name -match '^FiveLab-OS\.iso\.part(\d{3})$' } | Sort-Object name)
    $checksumAsset = $release.assets | Where-Object { $_.name -eq 'SHA256SUMS' } | Select-Object -First 1
    if ($parts.Count -eq 0 -or !$checksumAsset) {
        throw 'La publication ne contient pas toutes les parties ISO et le fichier SHA256SUMS.'
    }

    # Require a contiguous sequence: part000, part001, part002, ...
    for ($i = 0; $i -lt $parts.Count; $i++) {
        $expectedName = ('FiveLab-OS.iso.part{0:D3}' -f $i)
        if ($parts[$i].name -ne $expectedName) {
            throw "Il manque une partie ISO : $expectedName. Aucun assemblage ne sera effectué."
        }
    }

    $versionDir = Join-Path $WorkRoot $release.tag_name
    $downloadDir = Join-Path $versionDir 'parts'
    New-Item -ItemType Directory -Force -Path $downloadDir | Out-Null

    Write-Step "Téléchargement de l'image ($($parts.Count) partie(s))"
    $partPaths = @()
    foreach ($asset in $parts) {
        $target = Join-Path $downloadDir $asset.name
        Write-Host "Téléchargement : $($asset.name)" -ForegroundColor Gray
        Get-RemoteFile -Url $asset.browser_download_url -Path $target -ExpectedBytes ([long]$asset.size)
        $partPaths += $target
    }

    $checksumPath = Join-Path $versionDir 'SHA256SUMS'
    Write-Host 'Téléchargement du checksum SHA-256...' -ForegroundColor Gray
    Get-RemoteFile -Url $checksumAsset.browser_download_url -Path $checksumPath -ExpectedBytes ([long]$checksumAsset.size)

    $checksumText = Get-Content -LiteralPath $checksumPath -Raw
    $checksumMatch = [regex]::Match($checksumText, '(?im)^\s*([a-f0-9]{64})\s+\*?(?:.*/)?FiveLab-OS\.iso\s*$')
    if (!$checksumMatch.Success) {
        throw 'Le SHA256SUMS publié ne contient pas de ligne valide pour FiveLab-OS.iso.'
    }
    $expectedHash = $checksumMatch.Groups[1].Value.ToLowerInvariant()

    $isoPath = Join-Path $versionDir 'FiveLab-OS.iso'
    Write-Step 'Assemblage des parties en un seul fichier ISO'
    Join-IsoParts -PartPaths $partPaths -Destination $isoPath

    Write-Step 'Vérification de l’intégrité SHA-256'
    $actualHash = (Get-FileHash -LiteralPath $isoPath -Algorithm SHA256).Hash.ToLowerInvariant()
    if ($actualHash -ne $expectedHash) {
        Remove-Item -LiteralPath $isoPath -Force
        throw 'Le SHA-256 ne correspond pas à celui publié. L’ISO a été supprimée et ne sera pas utilisée.'
    }
    Write-Host "SHA-256 vérifié : $actualHash" -ForegroundColor Green

    Write-Step 'Téléchargement de Rufus depuis son dépôt officiel'
    $rufusRelease = Invoke-RestMethod -Uri 'https://api.github.com/repos/pbatard/rufus/releases/latest' -Headers $Headers
    $rufusAsset = $rufusRelease.assets | Where-Object { $_.name -match '^rufus-[0-9.]+p\.exe$' } | Select-Object -First 1
    if (!$rufusAsset) { throw 'La version portable officielle de Rufus est introuvable.' }
    $rufusPath = Join-Path $versionDir $rufusAsset.name
    Get-RemoteFile -Url $rufusAsset.browser_download_url -Path $rufusPath -ExpectedBytes ([long]$rufusAsset.size)

    $signature = Get-AuthenticodeSignature -FilePath $rufusPath
    if ($signature.Status -ne [System.Management.Automation.SignatureStatus]::Valid) {
        Remove-Item -LiteralPath $rufusPath -Force
        throw "La signature numérique de Rufus n’est pas valide ($($signature.Status)). Le programme ne sera pas exécuté."
    }
    Write-Host "Signature Rufus valide : $($signature.SignerCertificate.Subject)" -ForegroundColor Green

    Write-Host ''
    Write-Host '==============================================' -ForegroundColor Green
    Write-Host '          Téléchargement terminé' -ForegroundColor Green
    Write-Host '==============================================' -ForegroundColor Green
    Write-Host "ISO vérifiée : $isoPath" -ForegroundColor White
    Write-Host ''
    Write-Host 'Rufus va s’ouvrir ; l’Explorateur affichera le fichier ISO vérifié.' -ForegroundColor Cyan
    Write-Host 'IMPORTANT : dans Rufus, vérifie le NOM et la CAPACITÉ de la clé USB avant de cliquer sur DÉMARRER.' -ForegroundColor Yellow
    Write-Host 'Rufus effacera entièrement le périphérique choisi. Ne choisis jamais un SSD interne.' -ForegroundColor Red

    # Rufus does not document a supported command-line switch to preselect an ISO.
    # Open Rufus normally and show the verified ISO selected in File Explorer for easy selection.
    Start-Process -FilePath $rufusPath
    Start-Process -FilePath 'explorer.exe' -ArgumentList @('/select,', $isoPath)

    Write-Host ''
    Write-Host 'Dans Rufus, clique sur SELECTION et choisis le fichier FiveLab-OS.iso surligne dans l’Explorateur.' -ForegroundColor Green
    Write-Host 'Ensuite, vérifie le périphérique USB avant de cliquer sur DEMARRER.' -ForegroundColor Yellow
    Write-Host "Le dossier de téléchargement est : $versionDir" -ForegroundColor Gray
}
catch {
    Write-Host ''
    Write-Host 'ÉCHEC : FiveLab USB Creator a arrêté le processus.' -ForegroundColor Red
    Write-Host $_.Exception.Message -ForegroundColor Red
    Write-Host 'Aucun disque n’a été formaté par ce script.' -ForegroundColor Yellow
    exit 1
}
