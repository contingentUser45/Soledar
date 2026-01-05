import sys
import unittest
from unittest.mock import patch
import importlib

class TestStandalone(unittest.TestCase):
    def setUp(self):
        # Force unload of our modules to ensure fresh import logic runs
        for mod in ['simulator', 'ocr_processor', 'receipt_parser', 'main']:
            if mod in sys.modules:
                del sys.modules[mod]

    def test_missing_kivy(self):
        """Test that simulator handles missing Kivy correctly"""
        # Setting to None triggers ImportError on import
        with patch.dict(sys.modules, {'kivy': None, 'kivy.config': None}):
            try:
                import simulator
                print("\n[SUCCESS] Simulator imported without Kivy")
                self.assertFalse(simulator.HAS_KIVY, "HAS_KIVY should be False when Kivy is missing")
                self.assertTrue(hasattr(simulator, 'run_text_simulator'), "Should have text simulator fallback")
            except ImportError as e:
                self.fail(f"Simulator crashed on import when Kivy missing: {e}")
            except Exception as e:
                self.fail(f"Simulator crashed with unexpected error: {e}")

    def test_missing_ocr_deps(self):
        """Test that OCR processor handles missing CV2/Tesseract"""
        with patch.dict(sys.modules, {'cv2': None, 'pytesseract': None, 'numpy': None}):
            try:
                import ocr_processor
                print("\n[SUCCESS] OCR Processor imported without dependencies")
                ocr = ocr_processor.OCRProcessor()
                self.assertTrue(ocr_processor.MISSING_DEPS, "MISSING_DEPS should be True")
                
                # Test mock extraction
                text = ocr.extract_text("dummy.jpg")
                self.assertIn("SuperMart", text, "Should return mock receipt data in simplified mode")
                
            except ImportError as e:
                self.fail(f"OCR Processor crashed on import when deps missing: {e}")

if __name__ == '__main__':
    unittest.main()
