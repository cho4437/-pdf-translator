"""
Stage 3: Translation Engine
Sends translatable blocks to Claude API for Korean translation.
Includes context window for consistency.
"""

from typing import List, Optional
import anthropic
from loguru import logger
from src.stages.pdf_parser import TextBlock
from src.stages.classifier import BlockType
from config.settings import settings


SYSTEM_PROMPT = """You are an expert academic translator specialising in scientific research papers.
Translate the provided English text to Korean following these rules:
1. Use formal Korean academic style (학술적 문체, 합쇼체).
2. On first appearance of a technical term, write Korean then English in 
   parentheses, e.g. 트랜스포머(Transformer).
3. Keep citations [n], equations, URLs, DOIs, and author names unchanged.
4. Preserve any LaTeX or math notation exactly.
5. Return ONLY the translated Korean text — no preamble, no explanation."""


class TranslationEngine:
    """Stage 3: Translation Engine - Translate to Korean using Claude API."""

    def __init__(self):
        """Initialize translation engine with Anthropic client."""
        if not settings.ANTHROPIC_API_KEY:
            raise ValueError("ANTHROPIC_API_KEY environment variable not set")
        
        self.client = anthropic.Anthropic(api_key=settings.ANTHROPIC_API_KEY)
        self.model = settings.TRANSLATION_MODEL
        self.temperature = settings.TRANSLATION_TEMPERATURE
        self.context_window = settings.CONTEXT_WINDOW_SIZE
        self.previous_translation = ""

    def translate(self, blocks: List[TextBlock]) -> List[TextBlock]:
        """
        Translate all translatable blocks.
        
        Args:
            blocks: List of TextBlock objects
            
        Returns:
            Same blocks with translated content (in new field)
        """
        logger.info(f"Starting translation of {len(blocks)} blocks")
        
        for idx, block in enumerate(blocks):
            # Skip non-translatable types
            if block.block_type in [BlockType.EQUATION, BlockType.REFERENCE]:
                block.translated = block.content
                logger.debug(f"Skipping {block.block_type} block")
                continue
            
            # Translate body, heading, abstract, caption, author
            if block.block_type in [BlockType.BODY, BlockType.HEADING, BlockType.ABSTRACT, 
                                    BlockType.CAPTION, BlockType.AUTHOR, BlockType.TITLE]:
                try:
                    translated = self._translate_block(block)
                    block.translated = translated
                    self.previous_translation = translated[:self.context_window]
                    logger.debug(f"Translated block {idx+1}/{len(blocks)}")
                except Exception as e:
                    logger.error(f"Failed to translate block {idx+1}: {e}")
                    block.translated = block.content  # Fallback to original
                    block.translation_error = str(e)
            else:
                block.translated = block.content
        
        logger.info("Translation complete")
        return blocks

    def _translate_block(self, block: TextBlock) -> str:
        """
        Translate a single block using Claude API.
        
        Args:
            block: TextBlock to translate
            
        Returns:
            Translated Korean text
        """
        # Build context from previous translation
        context = ""
        if self.previous_translation:
            context = f"Previous context: {self.previous_translation}"
        
        # Build user message
        user_message = f"""{context}

Translate the following text to Korean:

{block.content}"""

        logger.debug(f"Calling Claude API for translation (model: {self.model})")
        
        response = self.client.messages.create(
            model=self.model,
            max_tokens=2000,
            temperature=self.temperature,
            system=SYSTEM_PROMPT,
            messages=[
                {
                    "role": "user",
                    "content": user_message
                }
            ]
        )
        
        translated_text = response.content[0].text.strip()
        return translated_text
