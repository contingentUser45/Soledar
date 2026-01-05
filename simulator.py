"""
Receipt Scanner Simulator
Runs the main application in a mobile-sized window to simulate the phone experience.
"""

import os
import sys

# Try to import Kivy, if not available, fall back to text mode
try:
    from kivy.config import Config
    
    # Configure Kivy window to simulate a phone (Pixel-ish dimensions)
    # 400x800 is a good "large phone" approximation that fits on most desktop screens
    Config.set('graphics', 'width', '405')
    Config.set('graphics', 'height', '720')
    Config.set('graphics', 'resizable', '0')  # Fixed size for simulation
    # Disable confusing input providers to prevent crashes on Windows
    Config.set('input', 'mouse', 'mouse,disable_multitouch')
    Config.set('input', 'wm_touch', '') 
    Config.set('input', 'wm_pen', '')
    
    # Import and run the main app
    from main import ReceiptScannerApp
    HAS_KIVY = True
except ImportError:
    HAS_KIVY = False
    print("Warning: Kivy not found. Simulator will run in Text Mode.")

def run_text_simulator():
    """Runs a text-based version of the scanner for environments without UI support"""
    print("\n" + "="*40)
    print("📱 TEXT-BASED MOBILE SIMULATOR")
    print("="*40)
    print("UI Framework (Kivy) is missing.")
    print("Running functional logic in CLI mode.")
    print("="*40 + "\n")
    
    from ocr_processor import OCRProcessor
    from receipt_parser import ReceiptParser
    
    ocr = OCRProcessor()
    parser = ReceiptParser()
    
    while True:
        print("\n--- SIMULATED HOME SCREEN ---")
        print("1. [📷 Camera] (Simulate Capture)")
        print("2. [📁 Upload] (Select File)")
        print("3. Exit")
        
        choice = input("\nTap an action (1-3): ").strip()
        
        if choice == '3':
            print("Closing App...")
            break
            
        elif choice == '1' or choice == '2':
            # Simulate the flow
            print("\n" + "-"*30)
            if choice == '1':
                print("📸 CAMERA SCREEN")
                input("Press Enter to 'Capture' photo...")
                # In text mode, we just pick a dummy file or expect one
                img_path = "mock_capture.jpg"
                print(f"Captured: {img_path}")
            else:
                print("📂 UPLOAD SCREEN")
                img_path = input("Enter path to image (or enter for default): ").strip()
                if not img_path:
                    img_path = "receipts/sample.png"
                    
            print(f"\nProcessing {img_path}...")
            
            # Run the actual logic
            text = ocr.extract_text(img_path)
            print("\n[Raw Text Extracted]")
            print(text[:100] + "..." if len(text) > 100 else text)
            
            data = parser.parse_receipt(text)
            
            print("\n" + "="*30)
            print("🧾 RESULTS SCREEN")
            print("="*30)
            print(f"Store:    {data.get('store_name')}")
            print(f"Date:     {data.get('date')}")
            print(f"Subtotal: {data.get('subtotal')}")
            print(f"Tax:      {data.get('tax')}")
            print(f"TOTAL:    {data.get('total')}")
            print("="*30)
            
            input("\nPress Enter to return Home...")

if __name__ == '__main__':
    print("starting Mobile Simulator...")
    
    # Ensure receipts directory exists for the simulator
    if not os.path.exists('receipts'):
        os.makedirs('receipts')

    if HAS_KIVY:
        print("Window size set to 405x720")
        print("LOADING SIMULATOR V3...")
        try:
            ReceiptScannerApp().run()
        except Exception as e:
            print(f"FATAL ERROR in UI: {e}")
            print("Falling back to text mode...")
            run_text_simulator()
    else:
        run_text_simulator()
