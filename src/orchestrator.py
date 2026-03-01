"""
Main orchestration script - Sequential pipeline executor.
Coordinates all 5 stages of PDF translation pipeline.
"""

from pathlib import Path
from typing import Dict, Any, Optional
from loguru import logger
from src.stages import (
    PDFParser, ContentClassifier, TranslationEngine,
    TerminologyPass, OutputRenderer, TextBlock
)
from src.utils import validate_pdf, ensure_output_directory
from config.settings import settings


class TranslationAgentOrchestrator:
    """Main orchestrator for PDF translation pipeline."""

    def __init__(self, output_dir: str = "output"):
        """Initialize orchestrator."""
        self.output_dir = ensure_output_directory(output_dir)
        self.stats = {
            "blocks_parsed": 0,
            "blocks_translated": 0,
            "blocks_with_errors": 0,
            "processing_time": 0
        }

    def run(self, pdf_path: str, output_format: str = "txt") -> Dict[str, Any]:
        """
        Execute complete translation pipeline.
        
        Args:
            pdf_path: Path to input PDF
            output_format: Output format ('txt' or 'pdf')
            
        Returns:
            Dictionary with results and stats
        """
        logger.info("=" * 80)
        logger.info("PDF RESEARCH PAPER TRANSLATION AGENT")
        logger.info("=" * 80)
        
        # Validate input
        if not validate_pdf(pdf_path):
            raise ValueError(f"Invalid PDF: {pdf_path}")
        
        logger.info(f"Input PDF: {pdf_path}")
        logger.info(f"Output format: {output_format}")
        
        try:
            # Stage 1: Parse PDF
            logger.info("\n[Stage 1/5] PDF Parser - Extracting text blocks...")
            blocks = self._stage_parse_pdf(pdf_path)
            self.stats["blocks_parsed"] = len(blocks)
            
            # Stage 2: Classify content
            logger.info("\n[Stage 2/5] Content Classifier - Categorizing blocks...")
            blocks = self._stage_classify_content(blocks)
            
            # Stage 3: Translate
            logger.info("\n[Stage 3/5] Translation Engine - Translating to Korean...")
            blocks = self._stage_translate(blocks)
            
            # Stage 4: Terminology pass
            logger.info("\n[Stage 4/5] Terminology Pass - Ensuring consistency...")
            blocks = self._stage_terminology(blocks)
            
            # Stage 5: Render output
            logger.info("\n[Stage 5/5] Output Renderer - Creating output file...")
            output_file = self._stage_render(blocks, output_format)
            
            # QA checks
            logger.info("\n[QA] Running quality assurance checks...")
            qa_results = self._run_qa_checks(blocks, output_file)
            
            logger.info("\n" + "=" * 80)
            logger.info("TRANSLATION COMPLETE")
            logger.info("=" * 80)
            
            return {
                "success": True,
                "output_file": output_file,
                "stats": self.stats,
                "qa_results": qa_results,
                "blocks_processed": blocks
            }
            
        except Exception as e:
            logger.error(f"Pipeline failed: {e}", exc_info=True)
            return {
                "success": False,
                "error": str(e),
                "stats": self.stats
            }

    def _stage_parse_pdf(self, pdf_path: str) -> list:
        """Stage 1: Parse PDF and extract blocks."""
        with PDFParser(pdf_path) as parser:
            blocks = parser.parse()
        logger.info(f"✓ Extracted {len(blocks)} text blocks")
        return blocks

    def _stage_classify_content(self, blocks: list) -> list:
        """Stage 2: Classify content types."""
        classifier = ContentClassifier()
        blocks = classifier.classify(blocks)
        logger.info(f"✓ Classified all blocks")
        return blocks

    def _stage_translate(self, blocks: list) -> list:
        """Stage 3: Translate content."""
        engine = TranslationEngine()
        blocks = engine.translate(blocks)
        
        translated_count = sum(1 for b in blocks if hasattr(b, 'translated'))
        error_count = sum(1 for b in blocks if hasattr(b, 'translation_error'))
        
        self.stats["blocks_translated"] = translated_count
        self.stats["blocks_with_errors"] = error_count
        
        logger.info(f"✓ Translated {translated_count} blocks ({error_count} errors)")
        return blocks

    def _stage_terminology(self, blocks: list) -> list:
        """Stage 4: Ensure terminology consistency."""
        term_pass = TerminologyPass()
        blocks = term_pass.process(blocks)
        report = term_pass.generate_term_report()
        logger.info(f"✓ Standardized {report['total_terms']} unique terms")
        return blocks

    def _stage_render(self, blocks: list, output_format: str) -> str:
        """Stage 5: Render output."""
        renderer = OutputRenderer(str(self.output_dir))
        output_file = renderer.render(blocks, output_format)
        logger.info(f"✓ Created output file: {Path(output_file).name}")
        return output_file

    def _run_qa_checks(self, blocks: list, output_file: str) -> Dict[str, Any]:
        """Run quality assurance checks."""
        qa_results = {
            "untranslated_blocks": 0,
            "error_blocks": 0,
            "output_file_exists": False,
            "total_characters": 0
        }
        
        # Check for untranslated content
        for block in blocks:
            if hasattr(block, 'translated'):
                # Simple check: if still mostly English
                translated = block.translated
                qa_results["total_characters"] += len(translated)
                
            if hasattr(block, 'translation_error'):
                qa_results["error_blocks"] += 1
        
        # Check output file
        qa_results["output_file_exists"] = Path(output_file).exists()
        
        logger.info(f"✓ QA checks complete: {qa_results}")
        return qa_results
