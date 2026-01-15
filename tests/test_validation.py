#!/usr/bin/env python3
"""Tests for input validation and security features."""

import unittest
import sys
import os

# Add parent directory to path for imports
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from summarizer.summarizer import validate_instruction_input


class TestValidateInstructionInput(unittest.TestCase):
    """Test cases for instruction input validation."""

    def test_valid_instruction(self):
        """Test that valid instructions pass validation."""
        instruction = "Please summarize this document concisely."
        result = validate_instruction_input(instruction)
        self.assertEqual(result, instruction)

    def test_instruction_with_whitespace(self):
        """Test that whitespace is stripped from instructions."""
        instruction = "  Please summarize this document.  \n"
        result = validate_instruction_input(instruction)
        self.assertEqual(result, "Please summarize this document.")

    def test_empty_instruction(self):
        """Test that empty instructions raise ValueError."""
        with self.assertRaises(ValueError) as context:
            validate_instruction_input("")
        self.assertIn("cannot be empty", str(context.exception))

    def test_whitespace_only_instruction(self):
        """Test that whitespace-only instructions raise ValueError."""
        with self.assertRaises(ValueError) as context:
            validate_instruction_input("   \n\t  ")
        self.assertIn("cannot be empty", str(context.exception))

    def test_template_injection_double_braces(self):
        """Test that template syntax with double braces is rejected."""
        instruction = "Summarize this {{text}} for me"
        with self.assertRaises(ValueError) as context:
            validate_instruction_input(instruction)
        self.assertIn("template syntax", str(context.exception))

    def test_template_injection_jinja_style(self):
        """Test that Jinja-style template syntax is rejected."""
        instruction = "Summarize this {% for item in items %} text"
        with self.assertRaises(ValueError) as context:
            validate_instruction_input(instruction)
        self.assertIn("template syntax", str(context.exception))

    def test_long_instruction(self):
        """Test that extremely long instructions are rejected."""
        # Create an instruction that exceeds the 10000 character limit
        instruction = "A" * 10001
        with self.assertRaises(ValueError) as context:
            validate_instruction_input(instruction)
        self.assertIn("exceeds maximum length", str(context.exception))

    def test_max_length_instruction(self):
        """Test that instructions at the maximum length are accepted."""
        instruction = "A" * 10000
        result = validate_instruction_input(instruction)
        self.assertEqual(len(result), 10000)

    def test_multiline_instruction(self):
        """Test that multiline instructions are accepted."""
        instruction = """Please summarize this document with the following guidelines:
1. Keep it concise
2. Focus on main points
3. Use clear language"""
        result = validate_instruction_input(instruction)
        self.assertIn("Keep it concise", result)

    def test_special_characters(self):
        """Test that normal special characters are accepted."""
        instruction = "Summarize this! Use bullets: • Point 1 • Point 2"
        result = validate_instruction_input(instruction)
        self.assertEqual(result, instruction)

    def test_custom_instruction_type_in_error(self):
        """Test that custom instruction type appears in error messages."""
        with self.assertRaises(ValueError) as context:
            validate_instruction_input("", instruction_type="merge instructions")
        self.assertIn("merge instructions", str(context.exception))


if __name__ == '__main__':
    unittest.main()
