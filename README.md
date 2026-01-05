# Receipt Scanner Android App

A Python-based Android application that uses OCR (Optical Character Recognition) to scan receipts and extract key financial information including store name, subtotal, taxes, and total amount.

## Features

- 📷 **Camera Capture**: Take photos of receipts directly from the app
- 📁 **Image Upload**: Upload existing receipt images from your device
- 🔍 **OCR Processing**: Extract text from receipts using Tesseract OCR
- 💰 **Financial Data Extraction**: Automatically identify and extract:
  - Store name
  - Subtotal
  - Tax amount
  - Total amount
- 📱 **Modern UI**: Clean, user-friendly interface built with Kivy

## Technology Stack

- **Framework**: Kivy (Python mobile app framework)
- **OCR Engine**: Tesseract OCR
- **Image Processing**: OpenCV, Pillow
- **Build Tool**: Buildozer (for Android APK compilation)

## Prerequisites

### For Desktop Testing (Windows/Mac/Linux)

1. **Python 3.8+**
2. **Tesseract OCR**
   - Windows: Download installer from [GitHub](https://github.com/UB-Mannheim/tesseract/wiki)
   - Mac: `brew install tesseract`
   - Linux: `sudo apt-get install tesseract-ocr`

### For Android Build (Linux/WSL Required)

1. **Linux or WSL** (Buildozer requires Linux)
2. **Build dependencies**:
   ```bash
   sudo apt update
   sudo apt install -y git zip unzip openjdk-17-jdk python3-pip autoconf libtool pkg-config zlib1g-dev libncurses5-dev libncursesw5-dev libtinfo5 cmake libffi-dev libssl-dev
   ```

## Installation

### 1. Clone or Download the Project

```bash
cd G:\Soledar
```

### 2. Install Python Dependencies

```bash
pip install -r requirements.txt
```

### 3. Verify Tesseract Installation

```bash
tesseract --version
```

If Tesseract is not found, you may need to add it to your PATH or configure the path in `ocr_processor.py`.

## Running the App

### Desktop Testing

You can run the app on your desktop for testing:

```bash
python main.py
```

**Note**: Camera functionality may be limited on desktop, but file upload should work perfectly.

### Testing with Sample Receipts

1. Create a `receipts` folder in the project directory
2. Add some receipt images (PNG, JPG, or JPEG)
3. Run the app and use "Upload Image" to test

## Building for Android

### 1. Install Buildozer

```bash
pip install buildozer
```

### 2. Initialize Buildozer (First Time Only)

The `buildozer.spec` file is already included, but you can regenerate it:

```bash
buildozer init
```

### 3. Build the APK

```bash
buildozer -v android debug
```

This will:
- Download the Android SDK and NDK
- Compile all dependencies
- Create an APK in `bin/` directory

**Note**: First build takes 30-60 minutes as it downloads and compiles everything.

### 4. Install on Android Device

```bash
buildozer android deploy run
```

Or manually install the APK from `bin/` folder.

## Project Structure

```
G:\Soledar\
├── main.py              # Main Kivy application with UI screens
├── ocr_processor.py     # OCR processing and image preprocessing
├── receipt_parser.py    # Receipt text parsing and data extraction
├── requirements.txt     # Python dependencies
├── buildozer.spec       # Android build configuration
├── README.md           # This file
└── receipts/           # Folder for captured/uploaded receipts (auto-created)
```

## How It Works

1. **Image Capture/Upload**: User takes a photo or uploads an image
2. **Preprocessing**: Image is converted to grayscale, denoised, and thresholded
3. **OCR Extraction**: Tesseract OCR extracts text from the processed image
4. **Pattern Matching**: Regex patterns identify key fields (subtotal, tax, total)
5. **Display Results**: Extracted information is shown in a clean interface

## Supported Receipt Formats

The app uses flexible pattern matching to handle various receipt formats:

- **Tax Labels**: TAX, SALES TAX, GST, HST, PST, VAT
- **Total Labels**: TOTAL, AMOUNT DUE, BALANCE DUE, GRAND TOTAL
- **Subtotal Labels**: SUBTOTAL, SUB TOTAL, SUB

## Troubleshooting

### OCR Not Working

1. Ensure Tesseract is installed and in PATH
2. Check image quality (clear, well-lit receipts work best)
3. Try preprocessing the image manually

### Android Build Fails

1. Ensure you're on Linux or WSL
2. Install all build dependencies
3. Check Buildozer logs in `.buildozer/` folder
4. Try cleaning and rebuilding:
   ```bash
   buildozer android clean
   buildozer -v android debug
   ```

### Low OCR Accuracy

- Use well-lit, clear photos
- Ensure receipt is flat and in focus
- Try adjusting preprocessing parameters in `ocr_processor.py`

## Future Enhancements

- [ ] Cloud OCR integration (Google Vision API) for better accuracy
- [ ] Database storage for scanned receipts
- [ ] Export to CSV/PDF
- [ ] Receipt categorization
- [ ] Multi-language support
- [ ] Barcode/QR code scanning

## License

This project is provided as-is for educational and personal use.

## Credits

Built with:
- [Kivy](https://kivy.org/) - Python mobile framework
- [Tesseract OCR](https://github.com/tesseract-ocr/tesseract) - OCR engine
- [OpenCV](https://opencv.org/) - Image processing
