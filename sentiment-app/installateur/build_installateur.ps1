[CmdletBinding()]
param(
    [string]$Roue,
    [string]$PythonVersion,
    [switch]$SansCompilation
)

$ErrorActionPreference = 'Stop'
$Root = Split-Path -Parent $PSScriptRoot
$Dist = Join-Path $Root 'dist'
$BuildRoot = Join-Path $PSScriptRoot 'build'
$AppDir = Join-Path $BuildRoot 'app'

function Stop-SiEchec {
    param([string]$Etape)
    if ($LASTEXITCODE -ne 0) {
        throw "$Etape a échoué (code $LASTEXITCODE)."
    }
}

function Invoke-Python {
    param([string[]]$Arguments)
    & $script:PythonExe @Arguments
    Stop-SiEchec "python $($Arguments -join ' ')"
}

function Resolve-Python {
    $venvPython = Join-Path $Root '.venv\Scripts\python.exe'
    if ($env:VIRTUAL_ENV) {
        $candidate = Join-Path $env:VIRTUAL_ENV 'Scripts\python.exe'
        if (Test-Path -LiteralPath $candidate) {
            return (Resolve-Path -LiteralPath $candidate).Path
        }
    }
    if (Test-Path -LiteralPath $venvPython) {
        return (Resolve-Path -LiteralPath $venvPython).Path
    }
    $command = Get-Command python -ErrorAction SilentlyContinue
    if ($command) {
        return $command.Source
    }
    throw 'Python actif introuvable. Activez l’environnement ayant entraîné le modèle.'
}

function Get-InstallerCompiler {
    $command = Get-Command ISCC.exe -ErrorAction SilentlyContinue
    if ($command) {
        return $command.Source
    }
    $paths = @(
        "${env:ProgramFiles(x86)}\Inno Setup 6\ISCC.exe",
        "$env:ProgramFiles\Inno Setup 6\ISCC.exe",
        "$env:LOCALAPPDATA\Programs\Inno Setup 6\ISCC.exe"
    )
    foreach ($path in $paths) {
        if (Test-Path -LiteralPath $path) {
            return $path
        }
    }
    return $null
}

Write-Output 'Étape 1/5 : vérifications'
$PythonExe = Resolve-Python
$pythonVersionActive = (& $PythonExe -c "import sys; print('.'.join(map(str, sys.version_info[:3])))").Trim()
Stop-SiEchec 'Lecture de la version Python active'
$versionParts = $pythonVersionActive.Split('.')
$pythonMajorMinor = "$($versionParts[0]).$($versionParts[1])"
$pythonAbi = "cp$($versionParts[0])$($versionParts[1])"

if (-not $PythonVersion) {
    if (($pythonMajorMinor -eq '3.11') -and ([version]$pythonVersionActive -ge [version]'3.11.10')) {
        throw "Python $pythonVersionActive n'a pas de paquet embarqué Windows. Relancez avec -PythonVersion 3.11.9."
    }
    $PythonVersion = $pythonVersionActive
}
if (($PythonVersion.Split('.')[0..1] -join '.') -ne $pythonMajorMinor) {
    throw "Le Python embarqué ($PythonVersion) doit avoir la même version majeure/mineure que l'environnement actif ($pythonMajorMinor)."
}

$pythonEnvSklearn = (& $PythonExe -c "import sklearn; print(sklearn.__version__)").Trim()
Stop-SiEchec 'Lecture de la version scikit-learn'
$projectMetadata = Get-Content -LiteralPath (Join-Path $Root 'pyproject.toml') -Raw
$requiredSklearn = [regex]::Match($projectMetadata, 'scikit-learn==([^",]+)').Groups[1].Value
if (-not $requiredSklearn -or $pythonEnvSklearn -ne $requiredSklearn) {
    throw "Versions incohérentes avec le modèle : l'environnement utilise scikit-learn $pythonEnvSklearn, le paquet exige $requiredSklearn. Réentraînez le modèle ou alignez pyproject.toml."
}

if ($Roue) {
    if (-not [System.IO.Path]::IsPathRooted($Roue)) {
        $Roue = Join-Path $Root $Roue
    }
} else {
    $latestWheel = Get-ChildItem -LiteralPath $Dist -Filter 'sentiment_app-*-py3-none-any.whl' |
        Sort-Object LastWriteTime -Descending |
        Select-Object -First 1
    if (-not $latestWheel) {
        throw "Aucune roue trouvée dans $Dist. Lancez python -m build."
    }
    $Roue = $latestWheel.FullName
}
if (-not (Test-Path -LiteralPath $Roue -PathType Leaf)) {
    throw "Roue introuvable : $Roue"
}
$Roue = (Resolve-Path -LiteralPath $Roue).Path
$wheelName = Split-Path -Leaf $Roue
if ($wheelName -notmatch '^sentiment_app-(?<version>[^-]+)-py3-none-any\.whl$') {
    throw "Nom de roue inattendu : $wheelName"
}
$AppVersion = $Matches.version
Write-Output "roue : $wheelName"
Write-Output "python actif : $pythonVersionActive ; python embarqué : $PythonVersion"
Write-Output "scikit-learn : $pythonEnvSklearn"

$compiler = $null
if (-not $SansCompilation) {
    $compiler = Get-InstallerCompiler
    if (-not $compiler) {
        throw 'Inno Setup introuvable. Installez JRSoftware.InnoSetup ou utilisez -SansCompilation.'
    }
}

Write-Output 'Étape 2/5 : Python embarqué'
if (Test-Path -LiteralPath $AppDir) {
    Remove-Item -LiteralPath $AppDir -Recurse -Force
}
$pythonDir = Join-Path $AppDir 'python'
$sitePackages = Join-Path $pythonDir 'Lib\site-packages'
New-Item -ItemType Directory -Path $sitePackages -Force | Out-Null
$archiveName = "python-$PythonVersion-embed-amd64.zip"
$archivePath = Join-Path $BuildRoot $archiveName
$pythonUrl = "https://www.python.org/ftp/python/$PythonVersion/$archiveName"
Write-Output "Téléchargement : $pythonUrl"
Invoke-WebRequest -Uri $pythonUrl -OutFile $archivePath -UseBasicParsing
Expand-Archive -LiteralPath $archivePath -DestinationPath $pythonDir -Force
Remove-Item -LiteralPath $archivePath -Force

$pthName = "python$($versionParts[0])$($versionParts[1])._pth"
$pthPath = Join-Path $pythonDir $pthName
if (-not (Test-Path -LiteralPath $pthPath)) {
    throw "Fichier d'isolation introuvable : $pthPath"
}
$pthLines = @(
    "python$($versionParts[0])$($versionParts[1]).zip",
    '.',
    'Lib\site-packages',
    'import site'
)
[System.IO.File]::WriteAllLines($pthPath, $pthLines, [System.Text.Encoding]::ASCII)
Write-Output "OK  $pthName : python$($versionParts[0])$($versionParts[1]).zip ; . ; Lib\site-packages"

$embeddedPython = Join-Path $pythonDir 'python.exe'
$getPip = Join-Path $BuildRoot 'get-pip.py'
Invoke-WebRequest -Uri 'https://bootstrap.pypa.io/get-pip.py' -OutFile $getPip -UseBasicParsing
& $embeddedPython $getPip --disable-pip-version-check --no-warn-script-location
Stop-SiEchec 'Installation de pip dans Python embarqué'
Remove-Item -LiteralPath $getPip -Force

Write-Output 'Étape 3/5 : installation de la roue et des dépendances'
$constraintsPath = Join-Path $BuildRoot 'contraintes.txt'
$freeze = & $PythonExe -m pip freeze
Stop-SiEchec 'pip freeze dans l’environnement actif'
[System.IO.File]::WriteAllLines($constraintsPath, [string[]]$freeze, [System.Text.Encoding]::ASCII)

$pipArgs = @(
    '-m', 'pip', 'install',
    '--disable-pip-version-check',
    '--no-warn-script-location',
    '--target', $sitePackages,
    '--platform', 'win_amd64',
    '--only-binary=:all:',
    '--implementation', 'cp',
    '--python-version', $pythonMajorMinor,
    '--abi', $pythonAbi,
    '--constraint', $constraintsPath,
    $Roue
)
& $embeddedPython @pipArgs
Stop-SiEchec 'Installation de la roue dans Python embarqué'

$sentimentCmd = Join-Path $AppDir 'sentiment.cmd'
Copy-Item -LiteralPath (Join-Path $PSScriptRoot 'sentiment.cmd') -Destination $sentimentCmd
Copy-Item -LiteralPath (Join-Path $PSScriptRoot 'LISEZMOI.txt') -Destination (Join-Path $AppDir 'LISEZMOI.txt')

Write-Output 'Étape 4/5 : vérification de build\app'
$previousPythonPath = $env:PYTHONPATH
try {
    $env:PYTHONPATH = Join-Path $Root 'src'
    $probe = & $embeddedPython -c "import sentiment_app, sys; print(sentiment_app.__file__); print(sys.executable); print('|'.join(sys.path))"
    Stop-SiEchec 'Test d’import dans Python embarqué'
} finally {
    $env:PYTHONPATH = $previousPythonPath
}
$probeLines = @($probe)
$installedPackage = $probeLines[0].Trim()
$embeddedExecutable = $probeLines[1].Trim()
$embeddedSite = [System.IO.Path]::GetFullPath($sitePackages).TrimEnd('\') + '\'
if (-not $installedPackage.StartsWith($embeddedSite, [System.StringComparison]::OrdinalIgnoreCase)) {
    throw "Le paquet n'est pas chargé depuis Python embarqué : $installedPackage"
}
if (-not $embeddedExecutable.StartsWith($pythonDir, [System.StringComparison]::OrdinalIgnoreCase)) {
    throw "Python inattendu : $embeddedExecutable"
}
if ($probeLines[2] -match [regex]::Escape((Join-Path $Root 'src'))) {
    throw 'PYTHONPATH a influencé le chemin d’import de Python embarqué.'
}
Write-Output 'OK  import isolé depuis build\app\python\Lib\site-packages'

if (-not $env:SystemRoot) {
    throw 'La variable SystemRoot est absente; impossible de tester sans Python dans PATH.'
}
$previousPath = $env:PATH
try {
    $env:PATH = Join-Path $env:SystemRoot 'System32'
    $cmdExe = Join-Path $env:SystemRoot 'System32\cmd.exe'
    & $cmdExe /c 'where.exe python >nul 2>nul'
    if ($LASTEXITCODE -eq 0) {
        throw 'Le test d’isolation a trouvé Python dans le PATH de test.'
    }
    Write-Output 'OK  aucun Python dans le PATH de test'

    $versionOutput = & $sentimentCmd --version 2>&1
    Stop-SiEchec 'Test de sentiment --version'
    if (($versionOutput -join ' ').Trim() -ne "sentiment $AppVersion") {
        throw "Version CLI inattendue : $($versionOutput -join ' ')"
    }
    Write-Output "OK  $versionOutput"

    $positiveOutput = & $sentimentCmd 'Livraison rapide, très satisfait' 2>&1
    Stop-SiEchec 'Test d’un avis positif'
    if (($positiveOutput -join ' ').Trim() -notmatch '^positive \(confiance \d+%\)$') {
        throw "Résultat positif inattendu : $($positiveOutput -join ' ')"
    }
    Write-Output "OK  $positiveOutput"

    $negativeOutput = & $sentimentCmd --json 'Colis abîmé, service client injoignable' 2>&1
    Stop-SiEchec 'Test JSON d’un avis négatif'
    try {
        $negativeResult = ($negativeOutput -join "`n") | ConvertFrom-Json
    } catch {
        throw "Sortie JSON invalide : $($negativeOutput -join ' ')"
    }
    if ($negativeResult.label -ne 'negative') {
        throw "Étiquette négative inattendue : $($negativeResult.label)"
    }
    Write-Output "OK  $($negativeOutput -join ' ')"

    $emptyOutputPath = Join-Path $BuildRoot 'empty-input-output.txt'
    $emptyCommand = 'call "' + $sentimentCmd + '" " " > "' + $emptyOutputPath + '" 2>&1'
    & $cmdExe /c $emptyCommand
    $emptyExitCode = $LASTEXITCODE
    try {
        $emptyOutput = [System.IO.File]::ReadAllText($emptyOutputPath).Trim()
    } finally {
        Remove-Item -LiteralPath $emptyOutputPath -Force -ErrorAction SilentlyContinue
    }
    if (($emptyExitCode -ne 2) -or ($emptyOutput -ne 'erreur : texte vide')) {
        throw "Gestion d’une entrée vide inattendue : code $emptyExitCode ; $emptyOutput"
    }
    Write-Output "OK  $emptyOutput (code $emptyExitCode)"
} finally {
    $env:PATH = $previousPath
}

$folderSize = (Get-ChildItem -LiteralPath $AppDir -Recurse -File | Measure-Object -Property Length -Sum).Sum
Write-Output ("Taille de build\app : {0:N1} Mo" -f ($folderSize / 1MB))

if ($SansCompilation) {
    Write-Output 'Compilation ignorée (-SansCompilation).'
    exit 0
}

Write-Output 'Étape 5/5 : compilation avec Inno Setup'
& $compiler "/DMyAppVersion=$AppVersion" (Join-Path $PSScriptRoot 'sentiment.iss')
Stop-SiEchec 'Compilation Inno Setup'
$installer = Join-Path $PSScriptRoot "Output\sentiment-app-$AppVersion-setup.exe"
if (-not (Test-Path -LiteralPath $installer -PathType Leaf)) {
    throw "Installateur attendu introuvable : $installer"
}
Write-Output "Installateur : $installer"
