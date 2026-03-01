"""
Stage 5: Output Renderer
Reconstructs translated content into PDF or TXT output with original layout.
"""

from typing import List
from pathlib import Path
from loguru import logger
from reportlab.lib.pagesizes import A4
from reportlab.platypus import SimpleDocTemplate, Paragraph, PageBreak, Spacer
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from src.stages.pdf_parser import TextBlock
from src.stages.classifier import BlockType


class OutputRenderer:
    """Stage 5: Output Renderer - Create translated PDF/TXT output."""

    def __init__(self, output_path: str = "output"):
        """Initialize renderer."""
        self.output_path = Path(output_path)
        self.output_path.mkdir(exist_ok=True)
        self._setup_styles()

    def _setup_styles(self):
        """Setup paragraph styles for different block types."""
        self.styles = getSampleStyleSheet()
        
        # Title style
        self.styles.add(ParagraphStyle(
            name='Title',
            parent=self.styles['Heading1'],
            fontSize=18,
            textColor='#000000',
            spaceAfter=12,
            alignment=1  # Center
        ))
        
        # Heading style
        self.styles.add(ParagraphStyle(
            name='SectionHeading',
            parent=self.styles['Heading2'],
            fontSize=14,
            textColor='#000000',
            spaceAfter=10,
            spaceBefore=10,
            fontName='Helvetica-Bold'
        ))
        
        # Abstract style
        self.styles.add(ParagraphStyle(
            name='Abstract',
            parent=self.styles['Normal'],
            fontSize=10,
            textColor='#333333',
            spaceAfter=8,
            leftIndent=0.5*inch
        ))
        
        # Body style
        self.styles.add(ParagraphStyle(
            name='BodyText',
            parent=self.styles['Normal'],
            fontSize=11,
            leading=16,
            spaceAfter=8,
            alignment=4  # Justify
        ))

    def render_to_txt(self, blocks: List[TextBlock], filename: str = "translated.txt") -> str:
        """
        Render translated blocks to plain text file.
        
        Args:
            blocks: List of TextBlock objects with translations
            filename: Output filename
            
        Returns:
            Path to output file
        """
        logger.info(f"Rendering to TXT: {filename}")
        
        output_file = self.output_path / filename
        
        with open(output_file, 'w', encoding='utf-8') as f:
            for block in blocks:
                translated = getattr(block, 'translated', block.content)
                
                # Add formatting based on block type
                if block.block_type == BlockType.TITLE:
                    f.write(f"\n{'='*80}\n{translated}\n{'='*80}\n\n")
                elif block.block_type == BlockType.HEADING:
                    f.write(f"\n{'─'*80}\n{translated}\n{'─'*80}\n\n")
                elif block.block_type in [BlockType.ABSTRACT, BlockType.CAPTION]:
                    f.write(f"[{block.block_type.upper()}]\n{translated}\n\n")
                else:
                    f.write(f"{translated}\n\n")
        
        logger.info(f"TXT file created: {output_file}")
        return str(output_file)

    def render_to_pdf(self, blocks: List[TextBlock], filename: str = "translated.pdf") -> str:
        """
        Render translated blocks to PDF file.
        Requires ReportLab and Korean font support.
        
        Args:
            blocks: List of TextBlock objects with translations
            filename: Output filename
            
        Returns:
            Path to output file
        """
        logger.info(f"Rendering to PDF: {filename}")
        
        output_file = self.output_path / filename
        
        try:
            # Create PDF document
            doc = SimpleDocTemplate(
                str(output_file),
                pagesize=A4,
                rightMargin=0.5*inch,
                leftMargin=0.5*inch,
                topMargin=0.5*inch,
                bottomMargin=0.5*inch
            )
            
            # Build story
            story = []
            
            for block in blocks:
                translated = getattr(block, 'translated', block.content)
                
                # Select appropriate style
                style = self._get_style(block.block_type)
                
                try:
                    para = Paragraph(translated, style)
                    story.append(para)
                    story.append(Spacer(1, 0.1*inch))
                except Exception as e:
                    logger.warning(f"Failed to add paragraph to PDF: {e}")
                    # Add as plain text wrapped in Paragraph
                    para = Paragraph(translated.replace('<', '&lt;').replace('>', '&gt;'), 
                                   self.styles['Normal'])
                    story.append(para)
            
            # Build PDF
            doc.build(story)
            logger.info(f"PDF file created: {output_file}")
            
        except Exception as e:
            logger.error(f"Failed to generate PDF: {e}")
            raise
        
        return str(output_file)

    def _get_style(self, block_type: BlockType) -> str:
        """Get ReportLab style name for block type."""
        style_map = {
            BlockType.TITLE: 'Title',
            BlockType.HEADING: 'SectionHeading',
            BlockType.ABSTRACT: 'Abstract',
            BlockType.CAPTION: 'Normal',
            BlockType.BODY: 'BodyText',
            BlockType.REFERENCE: 'Normal',
            BlockType.FOOTNOTE: 'Normal',
            BlockType.AUTHOR: 'Normal',
        }
        return style_map.get(block_type, 'Normal')

    def render(self, blocks: List[TextBlock], output_format: str = "txt") -> str:
        """
        Render translated blocks to output file.
        
        Args:
            blocks: List of TextBlock objects
            output_format: 'pdf' or 'txt'
            
        Returns:
            Path to output file
        """
        if output_format.lower() == "pdf":
            return self.render_to_pdf(blocks)
        else:
            return self.render_to_txt(blocks)
