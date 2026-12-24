# Builds dist\TrendyKey.exe (portable) and dist\TrendyKey-Windows-Setup.exe
$ErrorActionPreference = "Stop"
Set-Location (Split-Path -Parent $PSScriptRoot)

python -m PyInstaller --noconfirm --clean packaging\trendykey.spec
if ($LASTEXITCODE -ne 0) { exit 1 }

$version = python -c "import trendykey; print(trendykey.__version__)"
$iscc = "${env:ProgramFiles(x86)}\Inno Setup 6\ISCC.exe"
if (-not (Test-Path $iscc)) { throw "Inno Setup 6 is needed: choco install innosetup" }
& $iscc "/DAppVersion=$version" packaging\installer.iss
if ($LASTEXITCODE -ne 0) { exit 1 }
Get-ChildItem dist\*.exe
