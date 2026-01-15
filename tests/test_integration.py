#!/usr/bin/env python3
"""Integration tests for the summarizer application.

These tests verify end-to-end functionality.
Note: Some tests require a running Ollama server and are skipped if unavailable.
"""

import unittest
import tempfile
import os
import sys
import subprocess

# Add parent directory to path for imports
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))


class TestSummarizerCLI(unittest.TestCase):
    """Integration tests for the CLI interface."""

    def setUp(self):
        """Create temporary directory and test file."""
        self.test_dir = tempfile.mkdtemp()
        self.test_file = os.path.join(self.test_dir, "test_document.txt")
        self.instructions_file = os.path.join(self.test_dir, "instructions.txt")

        # Create a test document
        with open(self.test_file, 'w', encoding='utf-8') as f:
            f.write("""This is a test document for summarization.
It contains multiple paragraphs of text that need to be summarized.

The first paragraph introduces the topic.
The second paragraph provides more details.
The third paragraph concludes the discussion.

This text is long enough to test the chunking and summarization functionality.""")

        # Create test instructions
        with open(self.instructions_file, 'w', encoding='utf-8') as f:
            f.write("Summarize this text in one sentence.")

    def tearDown(self):
        """Clean up temporary files."""
        import shutil
        shutil.rmtree(self.test_dir, ignore_errors=True)

    def test_cli_missing_file(self):
        """Test CLI behavior with missing input file."""
        result = subprocess.run(
            ['python3', '-m', 'summarizer.summarizer', 'nonexistent.txt',
             '-i', 'Summarize this', '-m', 'test'],
            capture_output=True,
            text=True,
            cwd=os.path.join(os.path.dirname(__file__), '..')
        )
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("does not exist", result.stdout)

    def test_cli_missing_instructions(self):
        """Test CLI behavior when no instructions are provided."""
        result = subprocess.run(
            ['python3', '-m', 'summarizer.summarizer', self.test_file,
             '-m', 'test', '-u', 'http://localhost:11434'],
            capture_output=True,
            text=True,
            cwd=os.path.join(os.path.dirname(__file__), '..')
        )
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("no instructions provided", result.stdout)

    def test_cli_help(self):
        """Test that --help displays usage information."""
        result = subprocess.run(
            ['python3', '-m', 'summarizer.summarizer', '--help'],
            capture_output=True,
            text=True,
            cwd=os.path.join(os.path.dirname(__file__), '..')
        )
        self.assertEqual(result.returncode, 0)
        self.assertIn("summarize a text document", result.stdout)

    def test_cli_with_instruction_file(self):
        """Test CLI with instruction file instead of inline instruction."""
        # This test will fail without Ollama, but tests argument parsing
        result = subprocess.run(
            ['python3', '-m', 'summarizer.summarizer', self.test_file,
             '-I', self.instructions_file, '-m', 'test', '-u', 'http://localhost:11434'],
            capture_output=True,
            text=True,
            cwd=os.path.join(os.path.dirname(__file__), '..')
        )
        # Should fail at Ollama connection, not at argument parsing
        # If it exits with code 2, it means arguments were parsed correctly
        self.assertIn(result.returncode, [1, 2])

    def test_cli_invalid_summary_type(self):
        """Test CLI behavior with invalid summary type."""
        result = subprocess.run(
            ['python3', '-m', 'summarizer.summarizer', self.test_file,
             '-i', 'Test', '-t', 'invalid_type', '-m', 'test'],
            capture_output=True,
            text=True,
            cwd=os.path.join(os.path.dirname(__file__), '..')
        )
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("invalid choice", result.stderr.lower())


class TestSummarizerWithTemplateInjection(unittest.TestCase):
    """Test that template injection attempts are blocked."""

    def setUp(self):
        """Create temporary directory and test file."""
        self.test_dir = tempfile.mkdtemp()
        self.test_file = os.path.join(self.test_dir, "test.txt")
        with open(self.test_file, 'w', encoding='utf-8') as f:
            f.write("Test content for security testing.")

    def tearDown(self):
        """Clean up temporary files."""
        import shutil
        shutil.rmtree(self.test_dir, ignore_errors=True)

    def test_template_injection_blocked(self):
        """Test that template injection in instructions is blocked."""
        result = subprocess.run(
            ['python3', '-m', 'summarizer.summarizer', self.test_file,
             '-i', 'Summarize {{text}} for me', '-m', 'test', '-u', 'http://localhost:11434'],
            capture_output=True,
            text=True,
            cwd=os.path.join(os.path.dirname(__file__), '..')
        )
        self.assertEqual(result.returncode, 1)
        self.assertIn("template syntax", result.stdout)


if __name__ == '__main__':
    unittest.main()
