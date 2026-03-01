# Quick Start Guide

**Get started in 5 minutes!**

## 1. Install Dependencies (1 minute)

```bash
cd pdf_translator
python -m venv venv
source venv/bin/activate  # macOS/Linux
# OR: venv\Scripts\activate  # Windows

pip install -r requirements.txt
```

## 2. Configure API Key (1 minute)

```bash
cp .env.example .env
# Edit .env and add your Anthropic API key:
# ANTHROPIC_API_KEY=sk-ant-v0-...
```

Get your API key at: https://console.anthropic.com/account/keys

## 3. Verify Setup (1 minute)

```bash
python cli.py test
```

Expected output:
```
✓ All pipeline modules imported successfully
✓ API key configured
✓ All tests passed!
```

## 4. Translate Your First PDF! (2 minutes)

```bash
# Simple test - TXT output
python cli.py translate my_paper.pdf -o output -f txt

# Or generate PDF output
python cli.py translate my_paper.pdf -o output -f pdf
```

The translated file will be in the `output/` directory.

## 5. Check Results

```bash
# View configuration
python cli.py config

# View the translated file
cat output/translated.txt
```

---

## What Just Happened?

Your PDF was processed through this pipeline:

1. **PDF Parser** — Extracted text blocks with positioning
2. **Content Classifier** — Tagged sections (title, heading, body, etc.)
3. **Translation Engine** — Sent to Claude API for Korean translation
4. **Terminology Pass** — Ensured consistent technical term rendering
5. **Output Renderer** — Generated readable PDF/TXT output

---

## Useful Commands

```bash
# View full help
python cli.py --help

# Translate with detailed logging
LOG_LEVEL=DEBUG python cli.py translate paper.pdf

# Show current configuration
python cli.py config

# Run tests
python cli.py test
```

---

## Common Issues

| Issue | Solution |
|-------|----------|
| `API key not found` | Edit `.env` and add your ANTHROPIC_API_KEY |
| `ModuleNotFoundError` | Run `pip install -r requirements.txt` inside virtual env |
| `Translation is slow` | This is normal (1-2 sec per block via API) |
| `Large PDF fails` | For 50+ page papers, processing happens in chunks |

---

## Documentation

- **[Full Manual](README.md)** — Complete reference
- **[Architecture](ARCHITECTURE.md)** — System design & data flow
- **[API Reference](API_REFERENCE.md)** — Class and function documentation
- **[Setup Guide](SETUP.md)** — Detailed installation & troubleshooting

---

## Next Steps

1. ✅ Translate your first paper
2. 📖 Read the [README.md](README.md) for full features
3. ⚙️ Customize [config/glossary.json](config/glossary.json) with your terms
4. 🔗 Integrate into your workflow via Python API

---

**Ready? Start with:** `python cli.py translate paper.pdf -o output`

**Questions?** Check [SETUP.md](SETUP.md) for troubleshooting
