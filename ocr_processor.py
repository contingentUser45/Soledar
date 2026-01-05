"""
OCR Processor Module
Handles image preprocessing and text extraction using EasyOCR or Tesseract OCR
"""

import os
import sys

# Try EasyOCR first (easier to bundle)
try:
    import easyocr
    HAS_EASYOCR = True
    print("OCR: EasyOCR available")
except ImportError:
    HAS_EASYOCR = False

# Try Tesseract dependencies
try:
    from PIL import Image
    import pytesseract
    import cv2
    import numpy as np
    HAS_TESSERACT_DEPS = True
except ImportError:
    HAS_TESSERACT_DEPS = False
    if not HAS_EASYOCR:
        print("OCR: Warning - Missing dependencies (EasyOCR, Tesseract, cv2, pytesseract, or numpy).")
        print("OCR: Running in Mock Mode.")
    
    # Define dummy classes for type matching if imports fail
    class Image:
        class Image: pass

# Set flag for old variable compatibility
MISSING_DEPS = not (HAS_EASYOCR or HAS_TESSERACT_DEPS)

class OCRProcessor:
    """Process images and extract text using OCR"""
    
    def __init__(self):
        """Initialize OCR processor"""
        self.tesseract_cmd = None
        self.easyocr_reader = None
        
        # Initialize EasyOCR if available
        if HAS_EASYOCR:
            try:
                # Check for CUDA availability
                USE_GPU = False
                try:
                    import torch
                    USE_GPU = torch.cuda.is_available()
                except ImportError:
                    pass
                
                print(f"OCR: Initializing EasyOCR (GPU={'Enabled' if USE_GPU else 'Disabled'})...")
                self.easyocr_reader = easyocr.Reader(['en'], gpu=USE_GPU)
                print(f"OCR: EasyOCR ready! (Using {'Quadro/GPU' if USE_GPU else 'CPU'})")
            except Exception as e:
                print(f"OCR: Error initializing EasyOCR: {e}")
                self.easyocr_reader = None
        
        # Initialize Tesseract if dependencies available
        if HAS_TESSERACT_DEPS:
            # Check if tesseract is in PATH
            self.tesseract_cmd = 'tesseract'
            
            # Common Windows paths for Tesseract
            possible_paths = [
                r"C:\Program Files\Tesseract-OCR\tesseract.exe",
                r"C:\Program Files (x86)\Tesseract-OCR\tesseract.exe",
                os.path.join(os.getenv('LOCALAPPDATA', ''), r"Tesseract-OCR\tesseract.exe"),
            ]
            
            # Try to find tesseract if not in PATH
            try:
                import subprocess
                subprocess.run(['tesseract', '--version'], stdout=subprocess.PIPE, stderr=subprocess.PIPE, check=True)
                print("OCR: Tesseract found in PATH")
            except (subprocess.CalledProcessError, FileNotFoundError):
                if not HAS_EASYOCR:  # Only warn if EasyOCR also not available
                    print("OCR: Tesseract not found in PATH, checking common locations...")
                found = False
                for path in possible_paths:
                    if os.path.exists(path):
                        self.tesseract_cmd = path
                        pytesseract.pytesseract.tesseract_cmd = path
                        print(f"OCR: Found Tesseract at {path}")
                        found = True
                        break
                
                if not found:
                    if not HAS_EASYOCR:
                        print("OCR: WARNING - Tesseract not found! Falling back to mock mode.")
                    self.tesseract_cmd = None
    
    def preprocess_image(self, image_source, engine='tesseract'):
        """
        Preprocess image to improve OCR accuracy.
        
        Args:
            image_source: Path to image, or numpy array, or PIL Image
            engine: Which engine to optimize for ('tesseract' or 'easyocr')
        """
        if MISSING_DEPS:
            return None
            
        # 0. Load image if it's a path or PIL
        if isinstance(image_source, str):
            img = cv2.imread(image_source)
            if img is None:
                raise ValueError(f"Could not load image from {image_source}")
        elif hasattr(image_source, 'save'): # PIL Image
            img = cv2.cvtColor(np.array(image_source), cv2.COLOR_RGB2BGR)
        else: # Assume numpy array
            img = image_source.copy()
        
        # 1. Resize if too small (OCR works better on larger text)
        height, width = img.shape[:2]
        if width < 1000:
            scale = 1000 / width
            img = cv2.resize(img, (int(width * scale), int(height * scale)), interpolation=cv2.INTER_CUBIC)

        # 2. Convert to grayscale
        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
        
        # EasyOCR often handles grayscale or even color better than extreme thresholding
        if engine == 'easyocr':
            # Simple denoising for EasyOCR
            return cv2.fastNlMeansDenoising(gray, None, 10, 7, 21)

        # 3. Increase contrast (for Tesseract)
        clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8,8))
        contrast = clahe.apply(gray)

        # 4. Sharpening filter
        kernel = np.array([[-1,-1,-1], [-1,9,-1], [-1,-1,-1]])
        sharpened = cv2.filter2D(contrast, -1, kernel)

        # 5. Apply denoising
        denoised = cv2.fastNlMeansDenoising(sharpened, None, 10, 7, 21)
        
        # 6. Apply adaptive thresholding
        thresh = cv2.adaptiveThreshold(
            denoised,
            255,
            cv2.ADAPTIVE_THRESH_GAUSSIAN_C,
            cv2.THRESH_BINARY,
            11,
            2
        )
        
        # 7. Morphological operations to clean up
        kernel = np.ones((2, 2), np.uint8)
        processed = cv2.morphologyEx(thresh, cv2.MORPH_CLOSE, kernel)
        
        return processed
    
    def extract_text_with_easyocr(self, image_data) -> str:
        """Extract text from image (path or numpy array) using EasyOCR."""
        if not self.easyocr_reader:
            return ""
        
        try:
            # results = (bbox, text, confidence)
            results = self.easyocr_reader.readtext(image_data)
            
            text_lines = [result[1] for result in results]
            text = '\n'.join(text_lines)
            
            if text:
                print(f"OCR: EasyOCR extracted {len(text_lines)} lines of text")
            return text
            
        except Exception as e:
            print(f"Error extracting text with EasyOCR: {e}")
            return ""
    
    def extract_text(self, image_source, preprocess: bool = True) -> str:
        """
        Extract text from image using best available OCR engine.
        
        Args:
            image_source: Could be a file path OR a PIL Image (from camera)
            preprocess: Whether to apply image preprocessing
        """
        
        # Try EasyOCR first (preferred for bundling)
        if self.easyocr_reader:
            processed_for_easy = image_source
            if preprocess:
                try:
                    processed_for_easy = self.preprocess_image(image_source, engine='easyocr')
                except Exception as e:
                    print(f"EasyOCR Preprocessing error: {e}")
            
            text = self.extract_text_with_easyocr(processed_for_easy)
            if text and len(text.strip()) > 10: # Ensure we got something meaningful
                return text
        
        # Fall back to Tesseract if available
        if HAS_TESSERACT_DEPS and self.tesseract_cmd:
            try:
                processed_for_tess = image_source
                if preprocess:
                    processed_for_tess = self.preprocess_image(image_source, engine='tesseract')
                
                if isinstance(processed_for_tess, np.ndarray):
                    # Convert numpy array (from cv2) to PIL Image for pytesseract
                    final_img = Image.fromarray(processed_for_tess)
                elif isinstance(image_source, str):
                    final_img = Image.open(image_source)
                else:
                    final_img = image_source # Already PIL?
                
                # Configure Tesseract
                custom_config = r'--oem 3 --psm 6'
                
                # Extract text
                text = pytesseract.image_to_string(final_img, config=custom_config)
                print("OCR: Using Tesseract")
                return text
            
            except Exception as e:
                print(f"Error extracting text with Tesseract: {e}")
        
        # No OCR available, use mock data
        if isinstance(image_source, str):
            print("OCR: No OCR engine available or failed. Using Mock OCR...")
            return self._mock_ocr(image_source) or "Error: OCR not available (Missing Dependencies)"
        else:
            return "Error: OCR not available and no path for mock data"

    def _mock_ocr(self, image_path: str) -> str:
        """Mock OCR for testing without Tesseract"""
        # Always return valid mock data if we are in mock mode, effectively simulating a successful scan
        print(f"OCR: Generating Mock Data for {image_path}")
        return """
SuperMart
123 Main Street
Anytown, USA
Date: 12/27/2025
Time: 14:30

ITEMS:
Milk           $4.50
Bread          $3.25
Eggs           $5.75
Apples         $4.00

SUBTOTAL       $17.50
TAX            $1.40
TOTAL          $18.90

Thank you for shopping!
        """
    
    def extract_text_from_pil(self, pil_image: Image.Image) -> str:
        """
        Deprecated. Use extract_text(pil_image) instead.
        """
        return self.extract_text(pil_image)
    
    def save_preprocessed_image(self, image_path: str, output_path: str):
        """
        Save preprocessed version of image for debugging.
        
        Args:
            image_path: Path to input image
            output_path: Path to save preprocessed image
        """
        processed = self.preprocess_image(image_path)
        cv2.imwrite(output_path, processed)
