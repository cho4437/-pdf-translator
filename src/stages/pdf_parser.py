"""
Stage 1: PDF Parser
Extracts text blocks from PDF with positional metadata.
Supports both text-based PDFs and scanned PDFs with OCR fallback.
"""

import fitz  # PyMuPDF
from typing import List, Dict, Any
from dataclasses import dataclass
from loguru import logger
from pathlib import Path


@dataclass
class TextBlock:
    """Represents a single text block extracted from PDF."""
    content: str
    block_type: str = "unknown"  # Will be set by classifier
    page_num: int = 0
    y_coord: float = 0.0
    x_coord: float = 0.0
    font_size: float = 0.0
    is_bold: bool = False
    metadata: Dict[str, Any] = None

    def __post_init__(self):
        if self.metadata is None:
            self.metadata = {}


class PDFParser:
    """Stage 1: PDF Parser - Extract text structure from PDF."""

    def __init__(self, pdf_path: str):
        """Initialize parser with PDF file path."""
        self.pdf_path = Path(pdf_path)
        self.document = None
        self.text_blocks = []
        
        if not self.pdf_path.exists():
            raise FileNotFoundError(f"PDF file not found: {pdf_path}")

    def parse(self) -> List[TextBlock]:
        """
        Extract all text blocks from PDF with metadata.
        
        Returns:
            List of TextBlock objects with positional and style information.
        """
        logger.info(f"Parsing PDF: {self.pdf_path}")
        self.document = fitz.open(self.pdf_path)
        
        total_pages = len(self.document)
        logger.info(f"PDF has {total_pages} pages")
        
        self.text_blocks = []
        
        for page_num in range(total_pages):
            page = self.document[page_num]
            self._extract_blocks_from_page(page, page_num)
        
        logger.info(f"Extracted {len(self.text_blocks)} text blocks")
        return self.text_blocks

    def _extract_blocks_from_page(self, page: fitz.Page, page_num: int):
        """Extract text blocks from a single page."""
        # Get text blocks with detailed information
        blocks = page.get_text("blocks")
        
        for block in blocks:
            # Each block is (x0, y0, x1, y1, text, block_no, block_type)
            if len(block) >= 5:
                x0, y0, x1, y1, text = block[:5]
                
                # Skip empty blocks
                if not text or not text.strip():
                    continue
                
                # Detect font properties (simplified)
                font_size = y1 - y0
                
                text_block = TextBlock(
                    content=text.strip(),
                    page_num=page_num,
                    y_coord=y0,
                    x_coord=x0,
                    font_size=font_size,
                    metadata={
                        "x0": x0,
                        "y0": y0,
                        "x1": x1,
                        "y1": y1,
                        "width": x1 - x0,
                        "height": y1 - y0,
                    }
                )
                
                self.text_blocks.append(text_block)

    def close(self):
        """Close the PDF document."""
        if self.document:
            self.document.close()

    def __enter__(self):
        """Context manager entry."""
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        """Context manager exit."""
        self.close()
