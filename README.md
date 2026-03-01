# PDF Research Paper Translation Agent

> Intelligent translation of academic research papers from English to Korean using Claude AI

**Version:** 1.0  
**Status:** Confidential  
**Powered by:** Claude AI (claude-sonnet-4-20250514)

## Overview

This project implements an AI-powered agent that accepts English-language academic PDFs and produces high-quality Korean translations. The agent preserves document structure, academic tone, and non-translatable content (equations, citations, URLs).

### Core Features

✓ **Accurate Translation** - Uses Claude AI for semantically accurate academic Korean  
✓ **Academic Tone** - Maintains formal Korean academic writing style (합쇼체)  
✓ **Structure Preservation** - Retains headings, abstracts, captions, footnotes, references  
✓ **Smart Passthrough** - Equations, citations, URLs, DOIs automatically preserved  
✓ **Terminology Consistency** - Technical terms rendered consistently (한국어(English))  
✓ **Scalable** - Supports papers up to 50 pages with chunked processing  

---

## 🏗️ Architecture

The agent is built as a **5-stage sequential pipeline**:

### Stage 1: PDF Parser
- Extracts text blocks from PDF with positional metadata
- Uses PyMuPDF for reliable extraction
- Handles both text-based and OCR support for scanned documents

### Stage 2: Content Classifier
- Tags each block: title · abstract · heading · body · caption · footnote · equation · reference
- Uses regex patterns and heuristics for classification
- Preserves non-translatable content

### Stage 3: Translation Engine
- Sends translatable blocks to Claude API sequentially
- Maintains context window for consistency (200 chars from previous block)
- Applies academic Korean system prompt to every call

### Stage 4: Terminology Pass
- Scans all translations for technical terms
- Ensures consistent term rendering across document
- Applies predefined glossary of technical terms

### Stage 5: Output Renderer
- Reconstructs translated content into PDF or TXT format
- Preserves original layout and formatting
- Uses ReportLab for reflowable PDF generation

---

## 🚀 Quick Start

### Prerequisites

- Python 3.11+
- OpenAI API Key (stored in `ANTHROPIC_API_KEY` environment variable)

### Installation

1. Clone/navigate to project directory:
```bash
cd pdf_translator
```

2. Create virtual environment:
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. Install dependencies:
```bash
pip install -r requirements.txt
```

4. Configure API key:
```bash
cp .env.example .env
# Edit .env and add your ANTHROPIC_API_KEY
```

### Basic Usage

**Command Line Interface:**
```bash
# Translate to TXT format (default)
python cli.py translate path/to/paper.pdf -o output -f txt

# Translate to PDF format
python cli.py translate path/to/paper.pdf -o output -f pdf

# Check configuration
python cli.py config

# Run tests
python cli.py test
```

**Python Script:**
```python
from src.orchestrator import TranslationAgentOrchestrator

orchestrator = TranslationAgentOrchestrator(output_dir="output")
result = orchestrator.run("paper.pdf", output_format="txt")

if result['success']:
    print(f"Output: {result['output_file']}")
    print(f"Translated blocks: {result['stats']['blocks_translated']}")
```

---

## 📋 Project Structure

```
pdf_translator/
├── src/
│   ├── stages/
│   │   ├── pdf_parser.py          # Stage 1: Extract text blocks
│   │   ├── classifier.py          # Stage 2: Classify content types
│   │   ├── translation_engine.py  # Stage 3: Translate with Claude API
│   │   ├── terminology_pass.py    # Stage 4: Ensure consistency
│   │   └── output_renderer.py     # Stage 5: Generate PDF/TXT
│   ├── utils/
│   │   └── validators.py          # Validation utilities
│   └── orchestrator.py            # Main pipeline orchestrator
├── config/
│   ├── settings.py                # Configuration management
│   └── glossary.json              # Technical term glossary
├── cli.py                         # Command-line interface
├── sample_usage.py                # Usage examples
├── requirements.txt               # Python dependencies
├── .env.example                   # Environment template
└── README.md                      # This file
```

---

## ⚙️ Configuration

Edit `.env` file to customize:

```env
# API Configuration
ANTHROPIC_API_KEY=your_api_key_here

# PDF Processing
PDF_MAX_PAGES=50
PDF_DPI=300

# Translation Settings
TRANSLATION_MODEL=claude-sonnet-4-20250514
TRANSLATION_TEMPERATURE=0.3
CONTEXT_WINDOW_SIZE=200

# Output Settings
OUTPUT_FORMAT=pdf  # pdf or txt
OUTPUT_QUALITY=high  # high or standard

# Logging
LOG_LEVEL=INFO
```

---

## 📖 Translation Rules

| Rule | Behaviour |
|---|---|
| **Academic Register** | All output uses formal 합쇼체 style |
| **Technical Terms** | First: 한국어(English), Subsequent: Korean only |
| **Citations** | [1], [2,3] etc. — preserved unchanged |
| **Equations** | All LaTeX and math — preserved unchanged |
| **Author Names** | Passed through unchanged |
| **URLs / DOIs** | Passed through unchanged |
| **Figure/Table Labels** | "Figure 3", "Table 1" — preserved unchanged |
| **Section Numbers** | Numeric labels preserved; headings translated |
| **Abbreviations** | Original abbreviation retained + Korean expansion |

---

## 📊 API Usage

Each PDF is translated in sequential API calls to Claude, with context preservation:

```python
# ~200 chars of previous translation included as context
# Typical costs:
# - 10-page paper: ~$0.10-0.20 USD
# - 50-page paper: ~$0.50-1.00 USD
```

### Rate Limiting
- 80-100ms delay between API calls
- Automatic retry with exponential back-off on 429 errors
- Configurable in translation engine

---

## 🧪 Testing

Run tests to verify setup:
```bash
python cli.py test
```

Tests verify:
- ✓ All pipeline modules import correctly
- ✓ Configuration is valid
- ✓ API key is configured
- ✓ Output directories are writable

---

## 📝 Glossary Management

The `config/glossary.json` file contains predefined technical term translations:

```json
{
  "transformer": "트랜스포머",
  "attention mechanism": "어텐션 메커니즘",
  "neural network": "신경망",
  ...
}
```

Add custom terms or override defaults by editing this file. The terminology pass will apply these automatically.

---

## ⚠️ Edge Cases & Handling

| Scenario | Handling |
|---|---|
| **Scanned PDFs** | OCR via Tesseract (if installed) |
| **Multi-column layouts** | Column order detected via x-coordinate clustering |
| **Tables** | Cell text translated; structure preserved |
| **Figures/Images** | Passed through untouched; captions translated |
| **50+ pages** | Chunked processing with live progress |
| **Rate limiting (429)** | Automatic retry with exponential back-off |
| **Non-English PDF** | Detected and returns error before API call |
| **Password-protected** | User must decrypt file first |

---

## 🔍 Quality Assurance

The pipeline includes built-in QA checks:

- ✓ Untranslated segment detection
- ✓ Page count validation
- ✓ Error block reporting
- ✓ Terminology consistency check
- ✓ UTF-8 encoding validation

QA results displayed after translation completes:
```
QA Results:
  - Output file exists: True
  - Error blocks: 0
  - Total characters: 45,230
```

---

## 🐛 Troubleshooting

### "ANTHROPIC_API_KEY not found"
```bash
# Solution: Set environment variable
export ANTHROPIC_API_KEY="sk-..."  # macOS/Linux
set ANTHROPIC_API_KEY=sk-...       # Windows
```

### "Invalid PDF header"
```python
# Solution: Ensure file is valid PDF
# Use: python cli.py validate path/to/file.pdf
```

### "Translation timeout"
- Increase timeout in `config/settings.py`
- Check API rate limits
- Reduce `PDF_MAX_PAGES` for very long papers

### "Memory error on large PDFs"
- Process in chunks (automatic for 50+ pages)
- Increase system memory or split PDF manually

---

## 📚 Examples

### Example 1: Simple translation
```bash
python cli.py translate research_paper.pdf -o ./output -f txt
```

### Example 2: PDF output
```bash
python cli.py translate research_paper.pdf -f pdf
```

### Example 3: Custom output directory
```bash
python cli.py translate paper.pdf -o ./korean_translations
```

### Example 4: Programmatic usage
```python
from src.orchestrator import TranslationAgentOrchestrator

agent = TranslationAgentOrchestrator()
result = agent.run("paper.pdf", output_format="pdf")

print(f"Success: {result['success']}")
print(f"Output: {result['output_file']}")
print(f"Stats: {result['stats']}")
```

---

## 🔮 Future Enhancements

Planned features for v2.0:

- [ ] Custom glossary upload (CSV support)
- [ ] Human review UI for flagged translations
- [ ] Additional languages (JP, ZH, DE, FR)
- [ ] Batch processing with job queue
- [ ] Pixel-perfect PDF reconstruction
- [ ] Citation-aware context injection
- [ ] Web dashboard UI
- [ ] Real-time progress streaming

---

## 📄 License

Confidential - See LICENSE file

---

## 👥 Support

For issues or questions:
1. Check README and TROUBLESHOOTING sections
2. Review `.env.example` configuration 
3. Run `python cli.py test` to diagnose
4. Check logs in terminal output

---

**Agent Specification v1.0 · PDF Research Paper Translation Agent · March 2026 · Powered by Claude AI**
# -pdf-translator
