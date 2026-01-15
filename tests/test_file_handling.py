#!/usr/bin/env python3
"""Tests for file handling operations."""

import unittest
import tempfile
import os
import sys

# Add parent directory to path for imports
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from summarizer.summarizer import read_file_contents


class TestReadFileContents(unittest.TestCase):
    """Test cases for file reading functionality."""

    def setUp(self):
        """Create temporary directory for test files."""
        self.test_dir = tempfile.mkdtemp()

    def tearDown(self):
        """Clean up temporary files."""
        import shutil
        shutil.rmtree(self.test_dir, ignore_errors=True)

    def test_read_valid_file(self):
        """Test reading a valid text file."""
        test_file = os.path.join(self.test_dir, "test.txt")
        content = "This is a test file.\nWith multiple lines."
        with open(test_file, 'w', encoding='utf-8') as f:
            f.write(content)

        result = read_file_contents(test_file)
        self.assertEqual(result, content)

    def test_read_file_with_unicode(self):
        """Test reading a file with Unicode characters."""
        test_file = os.path.join(self.test_dir, "unicode.txt")
        content = "This has unicode: 日本語 and émojis 🎉"
        with open(test_file, 'w', encoding='utf-8') as f:
            f.write(content)

        result = read_file_contents(test_file)
        self.assertEqual(result, content)

    def test_read_nonexistent_file(self):
        """Test that reading a nonexistent file raises FileNotFoundError."""
        test_file = os.path.join(self.test_dir, "nonexistent.txt")
        with self.assertRaises(FileNotFoundError) as context:
            read_file_contents(test_file)
        self.assertIn("not found", str(context.exception))

    def test_read_empty_file(self):
        """Test that reading an empty file raises ValueError."""
        test_file = os.path.join(self.test_dir, "empty.txt")
        with open(test_file, 'w', encoding='utf-8') as f:
            f.write("")

        with self.assertRaises(ValueError) as context:
            read_file_contents(test_file)
        self.assertIn("is empty", str(context.exception))

    def test_read_whitespace_only_file(self):
        """Test that reading a file with only whitespace raises ValueError."""
        test_file = os.path.join(self.test_dir, "whitespace.txt")
        with open(test_file, 'w', encoding='utf-8') as f:
            f.write("   \n\t\n   ")

        with self.assertRaises(ValueError) as context:
            read_file_contents(test_file)
        self.assertIn("is empty", str(context.exception))

    def test_read_file_without_permissions(self):
        """Test that reading a file without permissions raises PermissionError."""
        test_file = os.path.join(self.test_dir, "noperm.txt")
        with open(test_file, 'w', encoding='utf-8') as f:
            f.write("Test content")

        # Remove read permissions
        os.chmod(test_file, 0o000)

        try:
            with self.assertRaises(PermissionError) as context:
                read_file_contents(test_file)
            self.assertIn("permission denied", str(context.exception).lower())
        finally:
            # Restore permissions for cleanup
            os.chmod(test_file, 0o644)

    def test_read_large_file(self):
        """Test reading a large file."""
        test_file = os.path.join(self.test_dir, "large.txt")
        content = "Line of text.\n" * 10000
        with open(test_file, 'w', encoding='utf-8') as f:
            f.write(content)

        result = read_file_contents(test_file)
        self.assertEqual(result, content)

    def test_read_file_with_special_chars(self):
        """Test reading a file with special characters."""
        test_file = os.path.join(self.test_dir, "special.txt")
        content = "Special chars: !@#$%^&*()[]{}|<>?/\\"
        with open(test_file, 'w', encoding='utf-8') as f:
            f.write(content)

        result = read_file_contents(test_file)
        self.assertEqual(result, content)


if __name__ == '__main__':
    unittest.main()
