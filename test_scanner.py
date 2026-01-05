"""
Test script for receipt scanner functionality
Tests OCR processing and receipt parsing with sample images
"""

from ocr_processor import OCRProcessor
from receipt_parser import ReceiptParser
import os


def test_receipt_scanner():
    """Test the receipt scanner with sample receipts"""
    
    print("=" * 60)
    print("Receipt Scanner Test")
    print("=" * 60)
    
    # Initialize processors
    ocr = OCRProcessor()
    parser = ReceiptParser()
    
    # Test with sample receipts directory
    receipts_dir = 'receipts'
    
    if not os.path.exists(receipts_dir):
        print(f"\n[ERROR] Receipts directory '{receipts_dir}' not found.")
        print("Please create the directory and add sample receipt images.")
        return
    
    # Get all image files
    image_files = [
        f for f in os.listdir(receipts_dir)
        if f.lower().endswith(('.png', '.jpg', '.jpeg'))
    ]
    
    if not image_files:
        print(f"\n[ERROR] No receipt images found in '{receipts_dir}'")
        print("Please add some receipt images (PNG, JPG, or JPEG)")
        return
    
    print(f"\n[OK] Found {len(image_files)} receipt images\n")
    
    # Test each receipt
    for i, image_file in enumerate(image_files, 1):
        image_path = os.path.join(receipts_dir, image_file)
        
        print(f"\n" + "-" * 60)
        print(f"Test {i}/{len(image_files)}: {image_file}")
        print("-" * 60)
        
        try:
            # Extract text
            print("Extracting text with OCR...")
            text = ocr.extract_text(image_path)
            
            if not text.strip():
                print("[WARN] No text extracted from image")
                continue
            
            print(f"[OK] Extracted {len(text)} characters")
            print(f"\nRaw OCR Text Preview (first 200 chars):")
            print("-" * 60)
            print(text[:200] + "..." if len(text) > 200 else text)
            print("-" * 60)
            
            # Parse receipt
            print("\nParsing receipt data...")
            results = parser.parse_receipt(text)
            
            # Display results
            print("\nExtracted Information:")
            print("-" * 60)
            print(f"Store Name:  {results['store_name'] or '[Not found]'}")
            print(f"Subtotal:    {results['subtotal'] or '[Not found]'}")
            print(f"Tax:         {results['tax'] or '[Not found]'}")
            print(f"Total:       {results['total'] or '[Not found]'}")
            print("-" * 60)
            
            # Validate
            is_valid = parser.validate_amounts(results)
            if results['subtotal'] and results['tax'] and results['total']:
                if is_valid:
                    print("[OK] Validation: Amounts are mathematically consistent")
                else:
                    print("[WARN] Validation: Amounts don't add up correctly")
            
        except Exception as e:
            print(f"[ERROR] Error processing receipt: {e}")
    
    print(f"\n{'=' * 60}")
    print("Test Complete")
    print('=' * 60)


if __name__ == '__main__':
    test_receipt_scanner()
