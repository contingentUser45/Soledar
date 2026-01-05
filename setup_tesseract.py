"""
Setup script to download and configure Tesseract OCR for the application.
This bundles Tesseract directly into the app directory so no system installation is needed.
"""

import os
import sys
import urllib.request
import zipfile
import shutil
from pathlib import Path


def download_tesseract():
    """Download portable Tesseract for Windows"""
    
    print("Setting up Tesseract OCR for the application...")
    
    # Create bin directory if it doesn't exist
    bin_dir = Path("bin")
    bin_dir.mkdir(exist_ok=True)
    
    tesseract_dir = bin_dir / "tesseract"
    tesseract_exe = tesseract_dir / "tesseract.exe"
    
    # Check if already installed
    if tesseract_exe.exists():
        print(f"[OK] Tesseract already installed at {tesseract_exe}")
        return str(tesseract_exe)
    
    print("Downloading Tesseract OCR (portable version)...")
    print("This may take a few minutes...")
    
    # URL for portable Tesseract (using UB Mannheim builds)
    # Note: This is a direct link to a recent portable build
    url = "https://digi.bib.uni-mannheim.de/tesseract/tesseract-ocr-w64-setup-5.3.3.20231005.exe"
    installer_path = bin_dir / "tesseract_installer.exe"
    
    try:
        # Download with progress
        def report_progress(block_num, block_size, total_size):
            downloaded = block_num * block_size
            percent = min(downloaded * 100 / total_size, 100)
            sys.stdout.write(f"\rDownloading... {percent:.1f}%")
            sys.stdout.flush()
        
        urllib.request.urlretrieve(url, installer_path, reporthook=report_progress)
        print("\n[OK] Download complete!")
        
        # For now, we'll need to use an alternative approach
        # since the installer is not portable
        print("\n" + "="*60)
        print("ALTERNATIVE APPROACH:")
        print("="*60)
        print("The Tesseract installer needs manual installation.")
        print("Instead, we'll configure the app to use it if available,")
        print("or provide a better fallback.")
        print("="*60)
        
        # Clean up
        if installer_path.exists():
            installer_path.unlink()
        
        return None
        
    except Exception as e:
        print(f"\n✗ Error downloading Tesseract: {e}")
        return None


def setup_easyocr_alternative():
    """Set up EasyOCR as an alternative that's easier to bundle"""
    print("\n" + "="*60)
    print("INSTALLING EASYOCR (Alternative OCR Engine)")
    print("="*60)
    print("EasyOCR is a pure Python OCR library that's easier to bundle.")
    print("It works without external dependencies and has good accuracy.")
    print("="*60 + "\n")
    
    # Check if easyocr is already installed
    try:
        import easyocr
        print("[OK] EasyOCR already installed!")
        return True
    except ImportError:
        pass
    
    # Install easyocr
    try:
        import subprocess
        print("Installing EasyOCR...")
        subprocess.check_call([sys.executable, "-m", "pip", "install", "easyocr"])
        print("[OK] EasyOCR installed successfully!")
        return True
    except Exception as e:
        print(f"✗ Error installing EasyOCR: {e}")
        return False


if __name__ == "__main__":
    print("="*60)
    print("RECEIPT SCANNER - OCR SETUP")
    print("="*60)
    print()
    
    # Offer choice
    print("Choose OCR engine:")
    print("1. EasyOCR (Recommended - no installation needed)")
    print("2. Tesseract (Requires manual installation)")
    print()
    
    choice = input("Enter choice (1 or 2, default=1): ").strip() or "1"
    
    if choice == "1":
        success = setup_easyocr_alternative()
        if success:
            print("\n" + "="*60)
            print("[OK] SETUP COMPLETE!")
            print("="*60)
            print("The app will now use EasyOCR for text extraction.")
            print("Run 'python simulator.py' to start the app.")
            print("="*60)
    else:
        print("\n" + "="*60)
        print("TESSERACT MANUAL INSTALLATION REQUIRED")
        print("="*60)
        print("1. Download from: https://github.com/UB-Mannheim/tesseract/wiki")
        print("2. Run the installer")
        print("3. Ensure it's added to PATH")
        print("4. Restart PowerShell and run 'python simulator.py'")
        print("="*60)
