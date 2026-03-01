#!/usr/bin/env python3
"""
CLI interface for PDF Translation Agent.
"""

import sys
import click
from pathlib import Path
from loguru import logger
from src.orchestrator import TranslationAgentOrchestrator
from config.settings import settings


# Configure logger
logger.remove()
logger.add(
    sys.stderr,
    format="<level>{level: <8}</level> | {message}",
    level=settings.LOG_LEVEL
)


@click.group()
def cli():
    """PDF Research Paper Translation Agent - Translate academic papers to Korean."""
    pass


@cli.command()
@click.argument('pdf_path', type=click.Path(exists=True))
@click.option(
    '--output',
    '-o',
    'output_dir',
    type=click.Path(),
    default='output',
    help='Output directory for translated files'
)
@click.option(
    '--format',
    '-f',
    'output_format',
    type=click.Choice(['txt', 'pdf'], case_sensitive=False),
    default='txt',
    help='Output format (txt or pdf)'
)
def translate(pdf_path: str, output_dir: str, output_format: str):
    """
    Translate a PDF research paper from English to Korean.
    
    Example:
        python cli.py translate path/to/paper.pdf -o output -f txt
    """
    click.echo("\n" + "="*80)
    click.echo("PDF RESEARCH PAPER TRANSLATION AGENT")
    click.echo("="*80 + "\n")
    
    orchestrator = TranslationAgentOrchestrator(output_dir=output_dir)
    result = orchestrator.run(pdf_path, output_format=output_format)
    
    if result['success']:
        click.secho("✓ Translation successful!", fg='green', bold=True)
        click.echo(f"\nOutput file: {result['output_file']}")
        click.echo(f"\nStats:")
        click.echo(f"  - Blocks parsed: {result['stats']['blocks_parsed']}")
        click.echo(f"  - Blocks translated: {result['stats']['blocks_translated']}")
        click.echo(f"  - Translation errors: {result['stats']['blocks_with_errors']}")
        click.echo(f"\nQA Results:")
        click.echo(f"  - Output file exists: {result['qa_results']['output_file_exists']}")
        click.echo(f"  - Error blocks: {result['qa_results']['error_blocks']}")
        click.echo(f"  - Total characters: {result['qa_results']['total_characters']}")
    else:
        click.secho(f"✗ Translation failed: {result['error']}", fg='red', bold=True)
        sys.exit(1)


@cli.command()
def test():
    """Run basic tests on the pipeline."""
    click.echo("Running tests...\n")
    
    # Test imports
    try:
        from src.stages import PDFParser, ContentClassifier, TranslationEngine
        from src.stages import TerminologyPass, OutputRenderer
        click.secho("✓ All pipeline modules imported successfully", fg='green')
    except ImportError as e:
        click.secho(f"✗ Import error: {e}", fg='red')
        sys.exit(1)
    
    # Test configuration
    try:
        if not settings.ANTHROPIC_API_KEY:
            click.secho("⚠ Warning: ANTHROPIC_API_KEY not set in environment", fg='yellow')
        else:
            click.secho("✓ API key configured", fg='green')
    except Exception as e:
        click.secho(f"✗ Configuration error: {e}", fg='red')
        sys.exit(1)
    
    click.echo("\nAll tests passed!")


@cli.command()
def config():
    """Show current configuration."""
    click.echo("\nCurrent Configuration:")
    click.echo(f"  Model: {settings.TRANSLATION_MODEL}")
    click.echo(f"  Temperature: {settings.TRANSLATION_TEMPERATURE}")
    click.echo(f"  Max pages: {settings.PDF_MAX_PAGES}")
    click.echo(f"  Output format: {settings.OUTPUT_FORMAT}")
    click.echo(f"  Log level: {settings.LOG_LEVEL}")
    
    # Check files
    click.echo("\nConfiguration files:")
    glossary_exists = Path(settings.TERMINOLOGY_GLOSSARY_PATH).exists()
    click.echo(f"  Glossary: {'✓' if glossary_exists else '✗'} {settings.TERMINOLOGY_GLOSSARY_PATH}")


if __name__ == '__main__':
    cli()
