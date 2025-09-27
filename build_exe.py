#!/usr/bin/env python3
"""
Build script for creating executable from FPL Team Planner
"""

import os
import sys
import subprocess
import shutil
from pathlib import Path

def build_executable():
    """Build the executable using PyInstaller"""
    
    # Check if PyInstaller is installed
    try:
        import PyInstaller
    except ImportError:
        print("PyInstaller not found. Installing...")
        subprocess.check_call([sys.executable, "-m", "pip", "install", "pyinstaller"])
    
    # Get the project root directory
    project_root = Path(__file__).parent
    
    # PyInstaller command
    cmd = [
        "pyinstaller",
        "--onefile",  # Create a single executable file
        "--windowed",  # Don't show console window
        "--name=FPL_Team_Planner",
        "--icon=icon.ico",  # Add icon if available
        "--add-data=src;src",  # Include source files
        "--hidden-import=tkinter",
        "--hidden-import=tkinter.ttk",
        "--hidden-import=tkinter.messagebox",
        "--hidden-import=tkinter.filedialog",
        "--hidden-import=tkinter.simpledialog",
        "--hidden-import=requests",
        "--hidden-import=pandas",
        "--hidden-import=numpy",
        "--hidden-import=matplotlib",
        "--hidden-import=seaborn",
        "main.py"
    ]
    
    # Remove icon parameter if icon file doesn't exist
    if not (project_root / "icon.ico").exists():
        cmd = [arg for arg in cmd if not arg.startswith("--icon")]
    
    print("Building executable...")
    print(f"Command: {' '.join(cmd)}")
    
    try:
        # Run PyInstaller
        subprocess.check_call(cmd, cwd=project_root)
        
        # Check if executable was created
        exe_path = project_root / "dist" / "FPL_Team_Planner.exe"
        if exe_path.exists():
            print(f"✅ Executable created successfully: {exe_path}")
            print(f"File size: {exe_path.stat().st_size / (1024*1024):.1f} MB")
        else:
            print("❌ Executable not found after build")
            return False
            
    except subprocess.CalledProcessError as e:
        print(f"❌ Build failed: {e}")
        return False
    
    return True

def create_installer():
    """Create an installer using NSIS (if available)"""
    nsis_script = """
!define APPNAME "FPL Team Planner"
!define COMPANYNAME "FPL Tools"
!define DESCRIPTION "Fantasy Premier League Team Planning Tool"
!define VERSIONMAJOR 1
!define VERSIONMINOR 0
!define VERSIONBUILD 0

!include "MUI2.nsh"

Name "${APPNAME}"
OutFile "FPL_Team_Planner_Installer.exe"
InstallDir "$PROGRAMFILES\\${APPNAME}"
RequestExecutionLevel admin

!insertmacro MUI_PAGE_WELCOME
!insertmacro MUI_PAGE_LICENSE "LICENSE.txt"
!insertmacro MUI_PAGE_DIRECTORY
!insertmacro MUI_PAGE_INSTFILES
!insertmacro MUI_PAGE_FINISH

!insertmacro MUI_UNPAGE_WELCOME
!insertmacro MUI_UNPAGE_CONFIRM
!insertmacro MUI_UNPAGE_INSTFILES
!insertmacro MUI_UNPAGE_FINISH

!insertmacro MUI_LANGUAGE "English"

Section "install"
    SetOutPath $INSTDIR
    File "dist\\FPL_Team_Planner.exe"
    
    CreateDirectory "$SMPROGRAMS\\${APPNAME}"
    CreateShortCut "$SMPROGRAMS\\${APPNAME}\\${APPNAME}.lnk" "$INSTDIR\\FPL_Team_Planner.exe"
    CreateShortCut "$DESKTOP\\${APPNAME}.lnk" "$INSTDIR\\FPL_Team_Planner.exe"
    
    WriteRegStr HKLM "Software\\Microsoft\\Windows\\CurrentVersion\\Uninstall\\${APPNAME}" "DisplayName" "${APPNAME}"
    WriteRegStr HKLM "Software\\Microsoft\\Windows\\CurrentVersion\\Uninstall\\${APPNAME}" "UninstallString" "$INSTDIR\\uninstall.exe"
    WriteRegStr HKLM "Software\\Microsoft\\Windows\\CurrentVersion\\Uninstall\\${APPNAME}" "InstallLocation" "$INSTDIR"
    WriteRegStr HKLM "Software\\Microsoft\\Windows\\CurrentVersion\\Uninstall\\${APPNAME}" "DisplayVersion" "${VERSIONMAJOR}.${VERSIONMINOR}.${VERSIONBUILD}"
    WriteRegStr HKLM "Software\\Microsoft\\Windows\\CurrentVersion\\Uninstall\\${APPNAME}" "Publisher" "${COMPANYNAME}"
    
    WriteUninstaller "$INSTDIR\\uninstall.exe"
SectionEnd

Section "uninstall"
    Delete "$INSTDIR\\FPL_Team_Planner.exe"
    Delete "$INSTDIR\\uninstall.exe"
    RMDir "$INSTDIR"
    
    Delete "$SMPROGRAMS\\${APPNAME}\\${APPNAME}.lnk"
    RMDir "$SMPROGRAMS\\${APPNAME}"
    Delete "$DESKTOP\\${APPNAME}.lnk"
    
    DeleteRegKey HKLM "Software\\Microsoft\\Windows\\CurrentVersion\\Uninstall\\${APPNAME}"
SectionEnd
"""
    
    # Write NSIS script
    with open("installer.nsi", "w") as f:
        f.write(nsis_script)
    
    print("NSIS installer script created: installer.nsi")
    print("To create installer, run: makensis installer.nsi")

def main():
    """Main build function"""
    print("FPL Team Planner - Build Script")
    print("=" * 40)
    
    # Build executable
    if build_executable():
        print("\n✅ Build completed successfully!")
        
        # Create installer script
        create_installer()
        
        print("\n📁 Output files:")
        print("  - dist/FPL_Team_Planner.exe (Standalone executable)")
        print("  - installer.nsi (NSIS installer script)")
        
        print("\n🚀 To run the application:")
        print("  - Double-click dist/FPL_Team_Planner.exe")
        
        print("\n📦 To create an installer:")
        print("  - Install NSIS from https://nsis.sourceforge.io/")
        print("  - Run: makensis installer.nsi")
        
    else:
        print("\n❌ Build failed!")
        sys.exit(1)

if __name__ == "__main__":
    main()
