# Setup & Installation Guide

## System Requirements

- **Python:** 3.11 or higher
- **OS:** macOS, Linux, or Windows
- **RAM:** Minimum 4GB (8GB+ recommended for 50+ page PDFs)
- **Disk:** 500MB free space for dependencies and output
- **Network:** Internet connection for Claude API calls

---

## Installation Steps

### 1. Clone/Navigate to Project

```bash
cd /Users/qcho/Documents/translation\ agent/pdf_translator
```

### 2. Create Python Virtual Environment

**macOS/Linux:**
```bash
python3 -m venv venv
source venv/bin/activate
```

**Windows:**
```bash
python -m venv venv
venv\Scripts\activate
```

### 3. Upgrade pip and Install Dependencies

```bash
pip install --upgrade pip
pip install -r requirements.txt
```

### 4. Configure Environment Variables

Copy the example file and edit it:

```bash
cp .env.example .env
```

Edit `.env` and add your Anthropic API key:

```env
ANTHROPIC_API_KEY=sk-ant-v0-your-actual-key-here

# Optional - only if you modify defaults
PDF_MAX_PAGES=50
TRANSLATION_TEMPERATURE=0.3
```

### 5. Verify Installation

```bash
python cli.py test
```

Expected output:
```
Running tests...

✓ All pipeline modules imported successfully
✓ API key configured
✓ All tests passed!
```

---

## Dependency Installation Details

The project requires the following packages:

### Core Dependencies

```
PyMuPDF==1.23.8              # PDF text extraction
anthropic==0.25.1            # Claude API client
langgraph==0.1.0             # Agent orchestration framework
```

### Translation & NLP

```
python-dotenv==1.0.0         # Environment variable management
```

### PDF Processing

```
reportlab==4.0.7             # PDF generation
pillow==10.1.0               # Image processing
```

### OCR (Optional - for scanned PDFs)

```
pytesseract==0.3.13
pdf2image==1.16.3
```

**Note:** Tesseract OCR requires system-level installation.

### Utilities

```
pydantic==2.5.0              # Data validation
click==8.1.7                 # CLI framework
loguru==0.7.2                # Logging
```

---

## Optional: OCR Setup (For Scanned PDFs)

To support scanned PDFs, install Tesseract OCR:

### macOS

```bash
# Using Homebrew
brew install tesseract
```

### Linux (Ubuntu/Debian)

```bash
sudo apt-get install tesseract-ocr
```

### Windows

1. Download installer from [GitHub releases](https://github.com/UB-Mannheim/tesseract/wiki)
2. Run `.exe` installer
3. Note installation path (typically `C:\Program Files\Tesseract-OCR`)
4. Update environment variable:
   ```bash
   set TESSERACT_PATH=C:\Program Files\Tesseract-OCR\tesseract.exe
   ```

### Verify Tesseract Installation

```bash
tesseract --version
```

---

## Project Initialization

### Create Output Directory

```bash
mkdir -p output
```

### Verify Project Structure

```bash
# macOS/Linux
find . -type f -name "*.py" | head -20

# Windows
dir /s *.py
```

You should see:
```
./src/stages/pdf_parser.py
./src/stages/classifier.py
./src/stages/translation_engine.py
./src/stages/terminology_pass.py
./src/stages/output_renderer.py
./src/orchestrator.py
./cli.py
...
```

---

## Obtaining API Key

### Get Anthropic API Key

1. Visit [console.anthropic.com](https://console.anthropic.com)
2. Sign up or log in
3. Navigate to "API keys" section
4. Click "Create new secret key"
5. Copy the key (format: `sk-ant-v0-...`)
6. **Store securely** (never commit to git)

### Add to .env File

```bash
# Edit .env
ANTHROPIC_API_KEY=sk-ant-v0-your-key-here
```

### Verify API Key Works

```bash
python -c "
from anthropic import Anthropic
client = Anthropic()
print('✓ API key is valid')
"
```

---

## Development Setup

### For Contributing/Development

```bash
# Install development dependencies
pip install -r requirements.txt

# Install development tools (optional)
pip install pytest pytest-cov black flake8
```

### Run Tests

```bash
python cli.py test
```

### Check Configuration

```bash
python cli.py config
```

---

## Troubleshooting Installation

### "ModuleNotFoundError: No module named 'anthropic'"

**Solution:** Ensure virtual environment is activated and dependencies installed:

```bash
# Check virtual environment is active (should show `(venv)` in prompt)
which python  # macOS/Linux - should show .../venv/bin/python

# Reinstall dependencies
pip install -r requirements.txt
```

### "ANTHROPIC_API_KEY not found"

**Solution:** Set environment variable:

```bash
# macOS/Linux - add to .env file
ANTHROPIC_API_KEY=sk-ant-v0-...

# Or set in shell
export ANTHROPIC_API_KEY=sk-ant-v0-...
```

### Permission Denied on cli.py

```bash
# Make executable
chmod +x cli.py

# Run with python
python cli.py translate paper.pdf
```

### "pip install" hangs or fails

```bash
# Try with timeout and retries
pip install --default-timeout=1000 -r requirements.txt

# Or upgrade pip first
pip install --upgrade pip
pip install -r requirements.txt
```

### "Bad interpreter" error on Windows

```bash
# Use python directly
python cli.py translate paper.pdf

# NOT
./cli.py translate paper.pdf
```

---

## Next Steps

1. **Verify setup:**
   ```bash
   python cli.py test
   ```

2. **Check configuration:**
   ```bash
   python cli.py config
   ```

3. **Try a simple translation:**
   ```bash
   python cli.py translate sample_paper.pdf -o ./output -f txt
   ```

4. **Read full documentation:**
   ```bash
   cat README.md
   ```

---

## Uninstall / Clean Up

### Deactivate Virtual Environment

```bash
deactivate
```

### Remove Virtual Environment

```bash
# macOS/Linux
rm -rf venv

# Windows
rmdir /s venv
```

### Remove Cached Files

```bash
# Python cache
find . -type d -name __pycache__ -exec rm -rf {} +
find . -type f -name "*.pyc" -delete

# pip cache
pip cache purge
```

---

## Getting Help

1. **Check logs:**
   ```bash
   python cli.py translate paper.pdf  # Shows detailed output
   ```

2. **Enable debug logging:**
   ```bash
   # Edit .env
   LOG_LEVEL=DEBUG
   ```

3. **Verify files:**
   ```bash
   python cli.py config  # Shows configuration
   ```

4. **Run diagnostics:**
   ```bash
   python cli.py test  # Runs health checks
   ```

---

**Setup Guide v1.0**  
Generated: March 2026
