# API Reference

## Main Classes

### TranslationAgentOrchestrator

Main orchestrator for the translation pipeline.

```python
class TranslationAgentOrchestrator:
    def __init__(self, output_dir: str = "output")
    def run(self, pdf_path: str, output_format: str = "txt") -> Dict[str, Any]
    def _stage_parse_pdf(self, pdf_path: str) -> list
    def _stage_classify_content(self, blocks: list) -> list
    def _stage_translate(self, blocks: list) -> list
    def _stage_terminology(self, blocks: list) -> list
    def _stage_render(self, blocks: list, output_format: str) -> str
    def _run_qa_checks(self, blocks: list, output_file: str) -> Dict[str, Any]
```

**Example:**
```python
from src.orchestrator import TranslationAgentOrchestrator

orchestrator = TranslationAgentOrchestrator(output_dir="translations")
result = orchestrator.run(
    pdf_path="research_paper.pdf",
    output_format="pdf"
)

print(result['output_file'])  # Path to translated PDF
print(result['stats'])         # Translation statistics
```

---

### PDFParser

Extracts text blocks from PDF files.

```python
class PDFParser:
    def __init__(self, pdf_path: str)
    def parse(self) -> List[TextBlock]
    def _extract_blocks_from_page(self, page: fitz.Page, page_num: int)
    def close(self)
```

**Example:**
```python
from src.stages import PDFParser

with PDFParser("document.pdf") as parser:
    blocks = parser.parse()
    
for block in blocks:
    print(f"Page {block.page_num}: {block.content[:50]}")
```

---

### ContentClassifier

Classifies text blocks by type.

```python
class ContentClassifier:
    def classify(self, blocks: List[TextBlock]) -> List[TextBlock]
    def _classify_block(self, block: TextBlock, idx: int, total: int) -> str
    def _is_equation(self, content: str) -> bool
    def _is_heading(self, content: str) -> bool
    def _is_caption(self, content: str) -> bool
```

**Example:**
```python
from src.stages import ContentClassifier, BlockType

classifier = ContentClassifier()
classified_blocks = classifier.classify(blocks)

for block in classified_blocks:
    if block.block_type == BlockType.HEADING:
        print(f"Heading: {block.content}")
```

---

### TranslationEngine

Translates content to Korean using Claude API.

```python
class TranslationEngine:
    def __init__(self)
    def translate(self, blocks: List[TextBlock]) -> List[TextBlock]
    def _translate_block(self, block: TextBlock) -> str
```

**Example:**
```python
from src.stages import TranslationEngine

engine = TranslationEngine()
translated_blocks = engine.translate(blocks)

for block in translated_blocks:
    print(f"Original: {block.content}")
    print(f"Korean:   {block.translated}")
```

---

### TerminologyPass

Ensures consistent technical term translation.

```python
class TerminologyPass:
    def __init__(self)
    def process(self, blocks: List[TextBlock]) -> List[TextBlock]
    def _identify_term_patterns(self, blocks: List[TextBlock])
    def _apply_consistency(self, text: str) -> str
    def generate_term_report(self) -> Dict[str, any]
```

**Example:**
```python
from src.stages import TerminologyPass

term_pass = TerminologyPass()
consistent_blocks = term_pass.process(blocks)

report = term_pass.generate_term_report()
print(f"Total terms: {report['total_terms']}")
print(f"Terms: {report['terms']}")
```

---

### OutputRenderer

Generates output PDF or TXT files.

```python
class OutputRenderer:
    def __init__(self, output_path: str = "output")
    def render_to_txt(self, blocks: List[TextBlock], filename: str = "translated.txt") -> str
    def render_to_pdf(self, blocks: List[TextBlock], filename: str = "translated.pdf") -> str
    def render(self, blocks: List[TextBlock], output_format: str = "txt") -> str
```

**Example:**
```python
from src.stages import OutputRenderer

renderer = OutputRenderer(output_path="output")

# Generate TXT
txt_file = renderer.render_to_txt(blocks, "translation.txt")

# Generate PDF
pdf_file = renderer.render_to_pdf(blocks, "translation.pdf")
```

---

## Data Models

### TextBlock

Represents a single text block extracted from PDF.

```python
@dataclass
class TextBlock:
    content: str                    # Text content
    block_type: str = "unknown"    # Classification type
    page_num: int = 0              # Page number (0-indexed)
    y_coord: float = 0.0           # Y coordinate on page
    x_coord: float = 0.0           # X coordinate on page
    font_size: float = 0.0         # Font size in points
    is_bold: bool = False          # Bold flag
    metadata: Dict[str, Any] = None # Additional metadata
```

**Additional Fields (added during processing):**
```python
translated: str                    # Korean translation (Stage 3)
translation_error: str             # Error message if translation failed
```

---

### BlockType

Enumeration of classification types.

```python
class BlockType(str, Enum):
    TITLE = "title"
    ABSTRACT = "abstract"
    HEADING = "heading"
    BODY = "body"
    CAPTION = "caption"
    FOOTNOTE = "footnote"
    EQUATION = "equation"
    REFERENCE = "reference"
    AUTHOR = "author"
    UNKNOWN = "unknown"
```

---

### Settings

Configuration for the entire system.

```python
class Settings:
    ANTHROPIC_API_KEY: str         # API key from environment
    PDF_MAX_PAGES: int = 50        # Maximum pages to process
    PDF_DPI: int = 300             # DPI for scanned PDFs
    TRANSLATION_MODEL: str         # Claude model ID
    TRANSLATION_TEMPERATURE: float # Temperature for generation
    CONTEXT_WINDOW_SIZE: int       # Previous context chars
    OUTPUT_FORMAT: str             # "pdf" or "txt"
    OUTPUT_QUALITY: str            # "high" or "standard"
    LOG_LEVEL: str                 # Logging level
```

**Access settings:**
```python
from config.settings import settings

print(settings.TRANSLATION_MODEL)       # "claude-sonnet-4-20250514"
print(settings.CONTEXT_WINDOW_SIZE)     # 200
```

---

## Utility Functions

### validators.py

```python
def validate_pdf(pdf_path: str) -> bool
    """Validate that file is a readable PDF."""

def get_file_hash(pdf_path: str) -> str
    """Get SHA256 hash of PDF file."""

def ensure_output_directory(output_dir: str = "output") -> Path
    """Ensure output directory exists."""

def sanitize_filename(filename: str) -> str
    """Remove special characters from filename."""
```

**Example:**
```python
from src.utils import validate_pdf, ensure_output_directory

if validate_pdf("paper.pdf"):
    output_dir = ensure_output_directory("translations")
    print(f"Ready to process in {output_dir}")
```

---

## CLI Commands

### translate

Translate a PDF file to Korean.

```bash
Usage: cli.py translate [OPTIONS] PDF_PATH
Options:
  -o, --output TEXT    Output directory (default: output)
  -f, --format TEXT    Output format: txt or pdf (default: txt)
  
Example:
  python cli.py translate paper.pdf -o ./korean -f pdf
```

### test

Run diagnostic tests.

```bash
Usage: cli.py test

Checks:
  - Module imports
  - API key configuration
  - Configuration files
```

### config

Display current configuration.

```bash
Usage: cli.py config

Shows:
  - Model settings
  - File paths
  - Feature flags
```

---

## Error Handling

### Common Exceptions

```python
# Invalid PDF
FileNotFoundError("PDF file not found: path/to/file.pdf")

# API Configuration
ValueError("ANTHROPIC_API_KEY environment variable not set")

# API Errors
anthropic.APIError("API request failed")
anthropic.RateLimitError("Rate limit exceeded")

# Output Errors
IOError("Failed to write output file")
```

### Exception Handling Example

```python
try:
    orchestrator.run("paper.pdf")
except FileNotFoundError as e:
    print(f"Error: {e}")
except ValueError as e:
    print(f"Configuration error: {e}")
except Exception as e:
    print(f"Unexpected error: {e}")
```

---

## Configuration Reference

### Environment Variables

```bash
# Required
ANTHROPIC_API_KEY=sk-...

# Optional (with defaults)
PDF_MAX_PAGES=50              # Maximum pages to process
PDF_DPI=300                   # DPI for OCR
TRANSLATION_MODEL=claude-sonnet-4-20250514
TRANSLATION_TEMPERATURE=0.3   # Lower = more deterministic
CONTEXT_WINDOW_SIZE=200       # Chars from previous block
OUTPUT_FORMAT=pdf             # pdf or txt
OUTPUT_QUALITY=high           # high or standard
LOG_LEVEL=INFO                # DEBUG, INFO, WARNING, ERROR
```

### Glossary Format

File: `config/glossary.json`

```json
{
  "english_term": "korean_term",
  "transformer": "트랜스포머",
  "neural network": "신경망",
  ...
}
```

---

## Performance Tips

1. **Reduce context window** for faster processing:
   ```
   CONTEXT_WINDOW_SIZE=100
   ```

2. **Process large papers in batches**:
   ```python
   # Split PDF manually, process separately
   ```

3. **Cache translations** for repeated terms:
   - Glossary is automatically cached
   - Update `config/glossary.json`

4. **Monitor API usage**:
   ```bash
   # Check logs for API call counts
   LOG_LEVEL=DEBUG
   ```

---

## Version History

**v1.0** (March 2026)
- Initial release
- 5-stage pipeline
- Claude API integration
- PDF and TXT output

---

Generated: March 2026
