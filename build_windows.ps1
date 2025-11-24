# build_windows.ps1
# Automates the build process for MTGA Draft Tool on Windows

Write-Host "Starting Build Process..." -ForegroundColor Cyan

# 1. Check for Inno Setup
$InnoSetupPath = "C:\Program Files (x86)\Inno Setup 6\ISCC.exe"
if (-not (Test-Path $InnoSetupPath)) {
    Write-Error "Inno Setup Compiler (ISCC.exe) not found at $InnoSetupPath. Please install Inno Setup 6."
    exit 1
}

# 2. Install/Upgrade Dependencies
Write-Host "Installing/Upgrading Python dependencies..." -ForegroundColor Yellow
try {
    python -m pip install --upgrade pip
    pip install -r requirements.txt
    pip install pywin32==306
    pip install pyinstaller==6.7.0
}
catch {
    Write-Error "Failed to install dependencies. Ensure Python is in your PATH."
    exit 1
}

# 3. Build Executable with PyInstaller
Write-Host "Building Executable..." -ForegroundColor Yellow
try {
    # Clean previous builds
    if (Test-Path "dist") { Remove-Item -Recurse -Force "dist" }
    if (Test-Path "build") { Remove-Item -Recurse -Force "build" }
    
    python -m PyInstaller main.py --onefile --noconsole -n MTGA_Draft_Tool --clean
    
    if (-not (Test-Path "dist\MTGA_Draft_Tool.exe")) {
        throw "PyInstaller failed to create the executable."
    }
}
catch {
    Write-Error "Build failed: $_"
    exit 1
}

# 4. Build Installer with Inno Setup
Write-Host "Building Installer..." -ForegroundColor Yellow
try {
    & $InnoSetupPath "builder\Installer.iss"
}
catch {
    Write-Error "Installer compilation failed: $_"
    exit 1
}

Write-Host "Build Complete! Installer located in builder\Output" -ForegroundColor Green
