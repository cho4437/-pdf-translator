# Architecture & Design Guide

## System Overview

```
┌─────────────────────────────────────────────────────────────┐
│  User Input (PDF)                                           │
└────────────────┬────────────────────────────────────────────┘
                 │
     ┌───────────▼───────────┐
     │   Stage 1: PDF Parser │  Extract text blocks with metadata
     └───────────┬───────────┘
                 │
     ┌───────────▼──────────────────┐
     │  Stage 2: Classifier          │  Tag block types
     └───────────┬──────────────────┘
                 │
     ┌───────────▼──────────────────────┐
     │  Stage 3: Translation Engine     │  Translate with Claude API
     └───────────┬──────────────────────┘
                 │
     ┌───────────▼─────────────────┐
     │  Stage 4: Terminology Pass   │  Ensure consistency
     └───────────┬─────────────────┘
                 │
     ┌───────────▼──────────────────┐
     │  Stage 5: Output Renderer    │  Generate PDF/TXT
     └───────────┬──────────────────┘
                 │
                 ▼
     ┌─────────────────────┐
     │  Output (PDF or TXT)│
     └─────────────────────┘
```

## Class Diagram

```
TextBlock (data class)
├── content: str
├── block_type: BlockType
├── page_num: int
├── y_coord, x_coord: float
├── font_size: float
├── metadata: Dict
└── translated: str (added by Stage 3)

BlockType (Enum)
├── TITLE
├── ABSTRACT
├── HEADING
├── BODY
├── CAPTION
├── FOOTNOTE
├── EQUATION
├── REFERENCE
└── AUTHOR

PDFParser
├── parse() -> List[TextBlock]
└── _extract_blocks_from_page()

ContentClassifier
├── classify() -> List[TextBlock]
├── _classify_block()
└── patterns: EQUATION, CITATION, URL, etc.

TranslationEngine
├── translate() -> List[TextBlock]
└── _translate_block() -> str

TerminologyPass
├── process() -> List[TextBlock]
├── _load_glossary()
└── _apply_consistency()

OutputRenderer
├── render() -> str
├── render_to_txt() -> str
└── render_to_pdf() -> str

TranslationAgentOrchestrator
├── run() -> Dict
├── _stage_parse_pdf()
├── _stage_classify_content()
├── _stage_translate()
├── _stage_terminology()
└── _stage_render()
```

## Data Flow

### Input: English PDF
↓

**Stage 1: Parse PDF**
```
PDF file → TextBlock[]
{
  content: "The transformer architecture...",
  page_num: 1,
  y_coord: 100.5,
  x_coord: 50.2,
  font_size: 11.0
}
```

↓

**Stage 2: Classify**
```
TextBlock[] → TextBlock[] with block_type
{
  ...,
  block_type: "body"  // or title, heading, equation, etc.
}
```

↓

**Stage 3: Translate**
```
For each block (if translatable):
  Claude API
    Input:  "The transformer architecture..."
    Output: "트랜스포머(Transformer) 아키텍처는..."
  
block.translated = "트랜스포머(Transformer) 아키텍처는..."
```

↓

**Stage 4: Terminology**
```
Unify term rendering:
  "transformer(Transformer)" → "트랜스포머(Transformer)"
  "Transformer" → "트랜스포머"
```

↓

**Stage 5: Render**
```
TextBlock[] → Output Document
  Format: PDF or TXT
  Layout: Original preserved
```

↓

### Output: Korean PDF/TXT

---

## Configuration Hierarchy

```
config/settings.py (Settings class)
  ├─ Environment Variables (.env)
  │  ├─ ANTHROPIC_API_KEY
  │  ├─ PDF_MAX_PAGES=50
  │  ├─ TRANSLATION_TEMPERATURE=0.3
  │  └─ OUTPUT_FORMAT=pdf
  │
  └─ Default Values (fallback)
     ├─ Model: claude-sonnet-4-20250514
     ├─ Temperature: 0.3
     └─ Log level: INFO
```

---

## Translation Prompt Engineering

### System Prompt Structure

```
ROLE: Expert academic translator
RULES:
  1. Formal Korean (합쇼체)
  2. Technical terms: 한국어(English) format
  3. Preserve citations [n], equations, URLs
  4. No explanations, only translation
  
INPUT: English text + previous context (200 chars)
OUTPUT: Pure Korean translation
```

### Context Window

Each translation includes previous block for consistency:
```
Previous: "트랜스포머는 self-attention 메커니즘을..."
Current:  "Translate: The attention mechanism allows..."
```

---

## Error Handling & Fallbacks

```
PDF Parsing Error
  ├─ Invalid PDF header → Raise FileNotFoundError
  ├─ Permission denied → Raise PermissionError
  └─ Scanned PDF → Trigger OCR (if available)

Translation Error
  ├─ API rate limit (429) → Retry with exponential backoff
  ├─ API error → Log and fallback to original text
  ├─ Malformed response → Log and use original
  └─ Timeout → Retry up to 3 times

Output Generation Error
  ├─ PDF generation → Fallback to TXT
  └─ Unicode error → Validate UTF-8 encoding
```

---

## Performance Considerations

### Time Complexity
- **Stage 1 (Parse)**: O(n) where n = number of text blocks
- **Stage 2 (Classify)**: O(n × m) where m = regex patterns (~10)
- **Stage 3 (Translate)**: O(n × t) where t = API latency (~1-2 sec/block)
- **Stage 4 (Terminology)**: O(n × k) where k = glossary terms (~20)
- **Stage 5 (Render)**: O(n × r) where r = rendering overhead

### Space Complexity
- **Memory**: O(n) for storing all blocks in memory
- **API calls**: n calls (one per translatable block)

### Typical Performance
- 10-page paper: ~2-3 minutes
- 30-page paper: ~5-8 minutes
- 50-page paper: ~10-15 minutes

### Cost Estimation
Using Claude API pricing (~$3/1M input tokens):
- Typical academic paper: 30,000-50,000 tokens
- 10 pages: ~$0.10
- 50 pages: ~$0.50

---

## Extension Points

### 1. Add New Classification Type

In `src/stages/classifier.py`:

```python
class BlockType(str, Enum):
    EMPHASIS = "emphasis"  # New type
    
def _classify_block(self, block):
    if self._is_emphasis(content):
        return BlockType.EMPHASIS
    
def _is_emphasis(self, content):
    # Add custom logic
    return content.startswith("*") and content.endswith("*")
```

### 2. Customize Translation Prompt

In `src/stages/translation_engine.py`:

```python
SYSTEM_PROMPT = """Your custom instructions..."""
```

### 3. Add Custom Glossary Terms

Edit `config/glossary.json`:

```json
{
  "your_term": "당신의_용어"
}
```

### 4. Implement Different Output Format

Create new renderer method:

```python
def render_to_docx(self, blocks):
    # Use python-docx library
    # Implement rendering logic
    pass
```

---

## Testing Strategy

### Unit Tests
- Test each stage independently
- Mock PDF parser, API responses
- Validate classification logic
- Check terminology application

### Integration Tests
- End-to-end pipeline with sample PDF
- Verify output format and content
- Check QA validations pass

### Performance Tests
- Time translation of 10/30/50 page papers
- Memory usage monitoring
- API call counting

---

## Deployment Considerations

### Prerequisites
- Python 3.11+
- Sufficient disk space for output PDFs
- API quota for Claude (rate limits)

### Environment Setup
```bash
# Required
export ANTHROPIC_API_KEY=sk-...

# Optional
export PDF_MAX_PAGES=100
export LOG_LEVEL=DEBUG
```

### Scaling for Batch Processing
For processing multiple PDFs:
```python
from pathlib import Path

pdf_dir = Path("papers")
for pdf in pdf_dir.glob("*.pdf"):
    orchestrator.run(str(pdf))
```

---

## Maintenance & Monitoring

### Logs
- Check `LOG_LEVEL` setting
- Monitor API response times
- Track translation errors

### Health Checks
```bash
python cli.py test  # Verify setup
python cli.py config  # Show configuration
```

### Common Issues
- API key expiration → Update .env
- Rate limiting → Add delays
- Memory issues → Process in batches
- Block encoding → Validate UTF-8

---

Generated: March 2026  
Version: 1.0
