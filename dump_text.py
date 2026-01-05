from ocr_processor import OCRProcessor
import os

ocr = OCRProcessor()
text = ocr.extract_text('receipts/sample_receipt_2.png')
print("--- FULL RAW TEXT ---")
print(text)
print("--- END ---")
