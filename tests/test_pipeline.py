"""
Tests for PDF Translation Agent
"""

import unittest
from pathlib import Path
from src.stages import PDFParser, ContentClassifier, BlockType
from src.stages import TerminologyPass, OutputRenderer
from src.utils import validate_pdf, sanitize_filename


class TestValidation(unittest.TestCase):
    """Test utility validation functions."""

    def test_sanitize_filename(self):
        """Test filename sanitization."""
        dirty = "my/file:name?.pdf"
        clean = sanitize_filename(dirty)
        self.assertNotIn("/", clean)
        self.assertNotIn(":", clean)
        self.assertNotIn("?", clean)

    def test_sanitize_preserves_valid(self):
        """Test that valid filename characters are preserved."""
        valid = "my_paper-v1.0.pdf"
        result = sanitize_filename(valid)
        self.assertEqual(valid, result)


class TestClassification(unittest.TestCase):
    """Test content classifier."""

    def setUp(self):
        """Set up test fixtures."""
        self.classifier = ContentClassifier()

    def test_equation_detection(self):
        """Test equation detection."""
        equation = "x² + y² = r²"
        is_eq = self.classifier._is_equation(equation)
        self.assertTrue(is_eq)

    def test_heading_detection(self):
        """Test heading detection."""
        heading = "1. Introduction"
        is_heading = self.classifier._is_heading(heading)
        self.assertTrue(is_heading)

    def test_caption_detection(self):
        """Test caption detection."""
        caption = "Figure 1: Sample architecture"
        is_caption = self.classifier._is_caption(caption)
        self.assertTrue(is_caption)


class TestTerminology(unittest.TestCase):
    """Test terminology pass."""

    def setUp(self):
        """Set up test fixtures."""
        self.term_pass = TerminologyPass()

    def test_glossary_loading(self):
        """Test that glossary loads."""
        glossary = self.term_pass.glossary
        self.assertIsInstance(glossary, dict)
        # Should have some default terms
        self.assertGreater(len(glossary), 0)


class TestConfiguration(unittest.TestCase):
    """Test configuration loading."""

    def test_settings_import(self):
        """Test that settings can be imported."""
        from config.settings import settings
        self.assertIsNotNone(settings)

    def test_settings_attributes(self):
        """Test that settings have required attributes."""
        from config.settings import settings
        self.assertTrue(hasattr(settings, 'TRANSLATION_MODEL'))
        self.assertTrue(hasattr(settings, 'PDF_MAX_PAGES'))


if __name__ == '__main__':
    unittest.main()
