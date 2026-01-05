"""
Receipt Scanner CLI
A lightweight command-line interface for the receipt scanner.
Usage: python cli.py [image_path]
"""

import argparse
import os
import sys
from ocr_processor import OCRProcessor
from receipt_parser import ReceiptParser

def print_header():
    print("=" * 60)
    print("🧾 Receipt Scanner CLI")
    print("=" * 60)

def print_result(label, value, color_code=None):
    # Simple ANSI colors if supported, else plain
    print(f"{label:<15} : {value}")

def scan_file(file_path, ocr, parser):
    print(f"\nProcessing: {os.path.basename(file_path)}")
    print("-" * 60)
    
    try:
        if not os.path.exists(file_path):
            print(f"❌ Error: File not found: {file_path}")
            return

        # Step 1: OCR
        print("🔍 Extracting text...", end='', flush=True)
        text = ocr.extract_text(file_path)
        print(" Done!")
        
        if not text or text.startswith("Error"):
            print(f"❌ OCR Log: {text}")
            return

        # Step 2: Parse
        print("📊 Parsing data...", end='', flush=True)
        results = parser.parse_receipt(text)
        print(" Done!\n")
        
        # Display Results
        print("Results:")
        print("-" * 20)
        print_result("Store", results['store_name'] or "Not detected")
        print_result("Subtotal", results['subtotal'] or "Not detected")
        print_result("Tax", results['tax'] or "Not detected")
        print_result("Total", results['total'] or "Not detected")
        print("-" * 20)
        
        # Validation
        if parser.validate_amounts(results):
             print("✅ Math Check: Valid")
        else:
             print("⚠️  Math Check: Inconsistent amounts")

    except Exception as e:
        print(f"\n❌ Error: {e}")

def main():
    parser = argparse.ArgumentParser(description="Receipt Scanner CLI")
    parser.add_argument("path", nargs="?", help="Path to receipt image or directory")
    args = parser.parse_args()
    
    print_header()
    
    # Initialize Core
    try:
        ocr = OCRProcessor()
        receipt_parser = ReceiptParser()
    except Exception as e:
        print(f"❌ Failed to initialize components: {e}")
        return

    # Determine interactive or argument mode
    target_path = args.path
    
    if not target_path:
        print("\nDrag and drop an image file here and press Enter")
        print("(or type 'exit' to quit)")
        while True:
            try:
                target_path = input("\n> ").strip().strip('"').strip("'")
                if target_path.lower() in ('exit', 'quit', 'q'):
                    break
                if not target_path:
                    continue
                scan_file(target_path, ocr, receipt_parser)
            except KeyboardInterrupt:
                break
    else:
        # Batch processing if directory
        if os.path.isdir(target_path):
            print(f"Scanning directory: {target_path}")
            valid_exts = ('.png', '.jpg', '.jpeg', '.bmp')
            for f in os.listdir(target_path):
                if f.lower().endswith(valid_exts):
                    scan_file(os.path.join(target_path, f), ocr, receipt_parser)
        else:
            scan_file(target_path, ocr, receipt_parser)

if __name__ == "__main__":
    main()
