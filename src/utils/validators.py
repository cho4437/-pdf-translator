"""
Utility functions for PDF translation agent.
"""

import hashlib
from pathlib import Path
from typing import Optional
from loguru import logger


def validate_pdf(pdf_path: str) -> bool:
    """
    Validate that file is a readable PDF.
    
    Args:
        pdf_path: Path to PDF file
        
    Returns:
        True if valid PDF, False otherwise
    """
    path = Path(pdf_path)
    
    if not path.exists():
        logger.error(f"File not found: {pdf_path}")
        return False
    
    if not path.suffix.lower() == '.pdf':
        logger.error(f"File is not a PDF: {pdf_path}")
        return False
    
    # Check PDF magic bytes
    with open(path, 'rb') as f:
        header = f.read(4)
        if header != b'%PDF':
            logger.error(f"Invalid PDF header: {pdf_path}")
            return False
    
    logger.info(f"PDF validation passed: {pdf_path}")
    return True


def get_file_hash(pdf_path: str) -> str:
    """
    Get SHA256 hash of PDF file for consistency checking.
    
    Args:
        pdf_path: Path to PDF file
        
    Returns:
        Hex digest of file hash
    """
    sha256_hash = hashlib.sha256()
    with open(pdf_path, "rb") as f:
        for byte_block in iter(lambda: f.read(4096), b""):
            sha256_hash.update(byte_block)
    return sha256_hash.hexdigest()


def ensure_output_directory(output_dir: str = "output") -> Path:
    """
    Ensure output directory exists.
    
    Args:
        output_dir: Path to output directory
        
    Returns:
        Path object pointing to output directory
    """
    path = Path(output_dir)
    path.mkdir(parents=True, exist_ok=True)
    logger.info(f"Output directory ready: {path}")
    return path


def sanitize_filename(filename: str) -> str:
    """
    Remove special characters from filename.
    
    Args:
        filename: Original filename
        
    Returns:
        Sanitized filename
    """
    import re
    # Remove special characters, keep only alphanumeric, underscore, hyphen, dot
    sanitized = re.sub(r'[^a-zA-Z0-9._-]', '_', filename)
    return sanitized
