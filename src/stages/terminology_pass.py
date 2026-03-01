"""
Stage 4: Terminology Pass
Ensures consistency of technical term rendering across the document.
"""

import json
import re
from typing import List, Dict
from loguru import logger
from src.stages.pdf_parser import TextBlock
from config.settings import settings


class TerminologyPass:
    """Stage 4: Terminology Pass - Ensure consistent term translation."""

    def __init__(self):
        """Initialize with glossary."""
        self.glossary = self._load_glossary()
        self.term_usage = {}  # Track first occurrence of each term

    def _load_glossary(self) -> Dict[str, str]:
        """Load predefined glossary of technical terms."""
        try:
            with open(settings.TERMINOLOGY_GLOSSARY_PATH, 'r', encoding='utf-8') as f:
                glossary = json.load(f)
                logger.info(f"Loaded glossary with {len(glossary)} terms")
                return glossary
        except FileNotFoundError:
            logger.warning(f"Glossary not found at {settings.TERMINOLOGY_GLOSSARY_PATH}")
            return {}

    def process(self, blocks: List[TextBlock]) -> List[TextBlock]:
        """
        Ensure terminology consistency across all translated blocks.
        
        Args:
            blocks: List of TextBlock objects with translations
            
        Returns:
            Same blocks with consistent terminology
        """
        logger.info("Starting terminology consistency pass")
        
        # First pass: identify all technical terms and their first translations
        self._identify_term_patterns(blocks)
        
        # Second pass: enforce consistency
        for block in blocks:
            if hasattr(block, 'translated') and block.translated:
                block.translated = self._apply_consistency(block.translated)
        
        logger.info(f"Found and standardized {len(self.term_usage)} unique terms")
        return blocks

    def _identify_term_patterns(self, blocks: List[TextBlock]):
        """Scan translated content to build term usage map."""
        for block in blocks:
            if hasattr(block, 'translated') and block.translated:
                # Find Korean(English) patterns
                pattern = r'(\w+한글\w+)\(([a-zA-Z\s]+)\)'
                matches = re.finditer(pattern, block.translated)
                
                for match in matches:
                    korean_term = match.group(1)
                    english_term = match.group(2).lower()
                    
                    if english_term not in self.term_usage:
                        self.term_usage[english_term] = korean_term

    def _apply_consistency(self, text: str) -> str:
        """
        Apply consistent terminology to text.
        Replace variant translations with canonical versions.
        """
        result = text
        
        # Apply glossary substitutions
        for english_term, korean_term in self.glossary.items():
            # Find this term in English within parentheses
            pattern = rf'\(({re.escape(english_term)})\)'
            # Replace with consistent Korean(English) format
            replacement = f'{korean_term}({english_term})'
            result = re.sub(pattern, replacement, result, flags=re.IGNORECASE)
        
        return result

    def generate_term_report(self) -> Dict[str, any]:
        """Generate report of all terms used in document."""
        return {
            "total_terms": len(self.term_usage),
            "terms": self.term_usage,
            "glossary_coverage": len(self.glossary)
        }
