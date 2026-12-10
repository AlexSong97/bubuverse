$ErrorActionPreference = "Stop"

Set-Location $PSScriptRoot

$Python = Join-Path $PSScriptRoot ".venv\Scripts\python.exe"
$AppName = "Bubuverse"
$Icon = Join-Path $PSScriptRoot "assets\bubuverse.ico"

Write-Host "`n========== Bubuverse Release Build =========="

if (-not (Test-Path $Python)) {
    throw "Python virtual environment not found."
}

if (-not (Test-Path "main.py")) {
    throw "main.py not found."
}

if (-not (Test-Path $Icon)) {
    throw "Application icon not found."
}

Write-Host "`nChecking Python syntax..."

& $Python -m compileall -q src main.py

if ($LASTEXITCODE -ne 0) {
    throw "Python syntax check failed."
}

Write-Host "`nChecking dependencies..."

& $Python -m pip check

if ($LASTEXITCODE -ne 0) {
    throw "Dependency check failed."
}

Write-Host "`nChecking character animations..."

$Characters = @("bubu", "dudu")

$Animations = @(
    "idle",
    "walk",
    "sleep",
    "eat",
    "happy",
    "angry",
    "bath",
    "fall",
    "drag",
    "hug",
    "kiss",
    "chase",
    "fight",
    "comfort",
    "reconcile"
)

foreach ($Character in $Characters) {
    foreach ($Animation in $Animations) {
        $Asset = "assets\animations\$Character\$Animation.gif"

        if (-not (Test-Path $Asset)) {
            throw "Missing animation: $Asset"
        }
    }
}

Write-Host "PASS: 30 character animations."

Write-Host "`nChecking couple animations..."

$CoupleAnimations = @(
    "hug",
    "kiss",
    "cuddle",
    "hold_hands",
    "head_pat",
    "cheek_kiss",
    "carry",
    "piggyback",
    "heart",
    "cling",
    "chase",
    "fight",
    "slap",
    "tickle",
    "prank",
    "stinky_feet",
    "stinky_socks",
    "food_steal",
    "tease",
    "pillow_fight",
    "comfort",
    "apologize",
    "reconcile",
    "jealous",
    "ignore",
    "cry_hug",
    "beg",
    "cheer_up",
    "eat_together",
    "cook_together",
    "sleep_together",
    "walk_together",
    "bath_together",
    "watch_tv",
    "shopping",
    "cleaning",
    "dance",
    "gift",
    "flowers",
    "goodnight"
)

foreach ($Animation in $CoupleAnimations) {
    $Asset = "assets\animations\couple\$Animation.gif"

    if (-not (Test-Path $Asset)) {
        throw "Missing couple animation: $Asset"
    }

    if ((Get-Item $Asset).Length -gt 2MB) {
        throw "Oversized animation: $Asset"
    }
}

Write-Host "PASS: 40 couple animations."
Write-Host "PASS: Application icon."

Write-Host "`nChecking PyInstaller..."

& $Python -m PyInstaller --version

if ($LASTEXITCODE -ne 0) {
    throw "PyInstaller is not installed."
}

Write-Host "`nBuilding Windows application..."

$BuildArguments = @(
    "--name", $AppName,
    "--onedir",
    "--windowed",
    "--clean",
    "--noconfirm",
    "--icon", $Icon,
    "--add-data", "assets/animations/bubu:assets/animations/bubu",
    "--add-data", "assets/animations/dudu:assets/animations/dudu",
    "--add-data", "assets/animations/couple:assets/animations/couple",
    "--add-data", "assets/bubuverse.ico:assets",
    "--exclude-module", "PySide6.QtMultimedia",
    "--exclude-module", "PySide6.QtMultimediaWidgets",
    "main.py"
)

& $Python -m PyInstaller @BuildArguments

if ($LASTEXITCODE -ne 0) {
    throw "Application build failed."
}

$OutputDirectory = Join-Path $PSScriptRoot "dist\$AppName"
$Executable = Join-Path $OutputDirectory "$AppName.exe"

if (-not (Test-Path $Executable)) {
    throw "Executable not found."
}

Write-Host "`nChecking packaged animation assets..."

$PackagedAssets = Join-Path $OutputDirectory "_internal\assets\animations"

foreach ($Character in $Characters) {
    foreach ($Animation in $Animations) {
        $Asset = Join-Path $PackagedAssets "$Character\$Animation.gif"

        if (-not (Test-Path $Asset)) {
            throw "Packaged animation missing: $Asset"
        }
    }
}

foreach ($Animation in $CoupleAnimations) {
    $Asset = Join-Path $PackagedAssets "couple\$Animation.gif"

    if (-not (Test-Path $Asset)) {
        throw "Packaged couple animation missing: $Asset"
    }
}

Write-Host "PASS: All 70 required animations packaged."

Write-Host "`nChecking package privacy..."

$Files = @(Get-ChildItem $OutputDirectory -Recurse -Force -File)

$SensitiveFiles = @(
    $Files | Where-Object {
        $_.Name -match '\.(db|sqlite|sqlite3|bak)(-(wal|shm|journal))?$' -or
        $_.Name -match '^(life|love|game_state|savegame)\.json$' -or
        $_.FullName -match '\\(private|backups|saves|userdata)\\'
    }
)

if ($SensitiveFiles.Count -gt 0) {
    $SensitiveFiles | Select-Object FullName | Format-Table -AutoSize

    throw "Sensitive data detected in release package."
}

Write-Host "PASS: No matching private save files detected."

$TotalBytes = ($Files | Measure-Object Length -Sum).Sum
$TotalMB = [math]::Round($TotalBytes / 1MB, 2)

Write-Host "`n========== BUILD SUCCESSFUL =========="
Write-Host "Executable: $Executable"
Write-Host "Package size: $TotalMB MB"
Write-Host "Total files: $($Files.Count)"
Write-Host "Character animations: 30"
Write-Host "Couple animations: 40"
Write-Host "Save file privacy check: PASS"
Write-Host "======================================"