"""
Stage 2: Content Classifier
Tags each text block with semantic type: title, abstract, heading, body, 
caption, footnote, equation, reference.
"""

import re
from typing import List
from enum import Enum
from loguru import logger
from src.stages.pdf_parser import TextBlock


class BlockType(str, Enum):
    """Enumeration of block content types."""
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


class ContentClassifier:
    """Stage 2: Content Classifier - Categorize text blocks."""

    # Regex patterns for detection
    EQUATION_PATTERN = re.compile(r'(\$.*?\$|\\\(.*?\\\)|\\\[.*?\\\]|^[0-9]+\.\s+[a-zA-Z]+.*?=)')
    CITATION_PATTERN = re.compile(r'\[\d+(?:,\s*\d+)*\]|\(\w+\s+et\s+al\.|\(Author.*?\)')
    URL_PATTERN = re.compile(r'https?://|www\.|doi\.org/')
    EQUATION_HEAVY = re.compile(r'[∑∏∫√∞α-ω≤≥≠±∓×÷∈∉∪∩⊂⊃∅∀∃]')
    
    def __init__(self):
        """Initialize classifier."""
        self.heading_keywords = [
            "introduction", "abstract", "methodology", "method", "result", 
            "results", "discussion", "conclusion", "reference", "acknowledgment",
            "table", "figure", "appendix", "abstract", "summary"
        ]

    def classify(self, blocks: List[TextBlock]) -> List[TextBlock]:
        """
        Classify each block by type.
        
        Args:
            blocks: List of TextBlock objects
            
        Returns:
            Same list with block_type field populated
        """
        logger.info(f"Classifying {len(blocks)} text blocks")
        
        for idx, block in enumerate(blocks):
            block.block_type = self._classify_block(block, idx, len(blocks))
        
        # Log summary
        type_counts = {}
        for block in blocks:
            type_counts[block.block_type] = type_counts.get(block.block_type, 0) + 1
        
        logger.info(f"Classification summary: {type_counts}")
        return blocks

    def _classify_block(self, block: TextBlock, idx: int, total: int) -> str:
        """Classify a single block."""
        content = block.content
        
        # Skip pure equations
        if self._is_equation(content):
            return BlockType.EQUATION
        
        # Very short blocks at start likely titles
        if idx < 3 and len(content.split()) < 15 and block.font_size > 12:
            return BlockType.TITLE
        
        # Author/affiliation patterns
        if self._is_author(content):
            return BlockType.AUTHOR
        
        # Abstract
        if "abstract" in content.lower()[:50]:
            return BlockType.ABSTRACT
        
        # Headings
        if self._is_heading(content):
            return BlockType.HEADING
        
        # Captions (Figure/Table labels)
        if self._is_caption(content):
            return BlockType.CAPTION
        
        # References section
        if self._is_reference(content):
            return BlockType.REFERENCE
        
        # Footnotes (usually shorter)
        if self._is_footnote(content):
            return BlockType.FOOTNOTE
        
        # Default to body text
        return BlockType.BODY

    def _is_equation(self, content: str) -> bool:
        """Check if content is an equation."""
        # Check for math delimiters
        if self.EQUATION_PATTERN.search(content):
            return True
        # Check for heavy math notation
        if self.EQUATION_HEAVY.search(content):
            return True
        # Check if mostly symbols
        if len(re.sub(r'[^a-zA-Z0-9\s]', '', content)) < len(content) * 0.3:
            return True
        return False

    def _is_author(self, content: str) -> bool:
        """Check if content is author information."""
        keywords = ["author", "affiliation", "department", "university", "correspondence"]
        return any(kw in content.lower()[:100] for kw in keywords)

    def _is_heading(self, content: str) -> bool:
        """Check if content is a section heading."""
        # Short lines with heading keywords
        if len(content.split()) < 10:
            lower = content.lower()
            if any(kw in lower for kw in self.heading_keywords):
                return True
        # Lines starting with numbers (1., 2.1, etc.)
        if re.match(r'^\d+\.', content):
            return True
        return False

    def _is_caption(self, content: str) -> bool:
        """Check if content is a figure/table caption."""
        return bool(re.match(r'^(Figure|Table|Fig\.|Tbl\.)\s+\d+', content, re.IGNORECASE))

    def _is_reference(self, content: str) -> bool:
        """Check if content is a bibliography reference."""
        # Usually starts with author names and contains year
        has_citation_format = bool(re.match(r'^\[?\d+\]?|^[A-Z][a-z]+', content))
        has_year = bool(re.search(r'\(20\d{2}\)|\[20\d{2}\]', content))
        return has_citation_format and has_year

    def _is_footnote(self, content: str) -> bool:
        """Check if content is a footnote."""
        # Starts with superscript number or asterisk
        return bool(re.match(r'^[\*†‡§¶\d]+\s+', content)) and len(content.split()) < 30
