"""Tests for CommandParser — stdlib unittest only."""

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

import unittest
import tempfile
from src.handlers.command_parser import CommandParser, ParseError
from src.handlers.commands import AddChildCommand, GetRelationshipCommand


class TestParseLineSyntax(unittest.TestCase):

    def setUp(self):
        self.parser = CommandParser()

    def test_parse_add_child_returns_correct_command(self):
        cmd = self.parser.parse_line("ADD_CHILD Flora Minerva Female")
        self.assertIsInstance(cmd, AddChildCommand)
        self.assertEqual(cmd.mother_name, "Flora")
        self.assertEqual(cmd.child_name, "Minerva")
        self.assertEqual(cmd.gender, "Female")

    def test_parse_get_relationship_returns_correct_command(self):
        cmd = self.parser.parse_line("GET_RELATIONSHIP Remus Maternal-Aunt")
        self.assertIsInstance(cmd, GetRelationshipCommand)
        self.assertEqual(cmd.name, "Remus")
        self.assertEqual(cmd.relationship, "Maternal-Aunt")

    def test_blank_line_returns_none(self):
        self.assertIsNone(self.parser.parse_line(""))
        self.assertIsNone(self.parser.parse_line("   "))

    def test_comment_line_returns_none(self):
        self.assertIsNone(self.parser.parse_line("# this is a comment"))

    def test_unknown_verb_raises_parse_error(self):
        with self.assertRaises(ParseError):
            self.parser.parse_line("DELETE_PERSON Arthur")

    def test_add_child_too_few_args_raises(self):
        with self.assertRaises(ParseError):
            self.parser.parse_line("ADD_CHILD Flora Minerva")

    def test_add_child_too_many_args_raises(self):
        with self.assertRaises(ParseError):
            self.parser.parse_line("ADD_CHILD Flora Minerva Female Extra")

    def test_get_relationship_too_few_args_raises(self):
        with self.assertRaises(ParseError):
            self.parser.parse_line("GET_RELATIONSHIP Remus")

    def test_get_relationship_too_many_args_raises(self):
        with self.assertRaises(ParseError):
            self.parser.parse_line("GET_RELATIONSHIP Remus Siblings Extra")

    def test_extra_whitespace_is_handled(self):
        cmd = self.parser.parse_line("  ADD_CHILD   Flora   Minerva   Female  ")
        self.assertIsInstance(cmd, AddChildCommand)
        self.assertEqual(cmd.mother_name, "Flora")


class TestParseFile(unittest.TestCase):

    def setUp(self):
        self.parser = CommandParser()

    def _write_temp_file(self, content: str) -> str:
        with tempfile.NamedTemporaryFile(mode="w", suffix=".txt", delete=False) as f:
            f.write(content)
            return f.name

    def test_parse_file_returns_all_commands(self):
        path = self._write_temp_file(
            "ADD_CHILD Flora Minerva Female\n"
            "GET_RELATIONSHIP Remus Maternal-Aunt\n"
            "GET_RELATIONSHIP Minerva Siblings\n"
        )
        cmds = self.parser.parse_file(path)
        self.assertEqual(len(cmds), 3)
        self.assertIsInstance(cmds[0], AddChildCommand)
        self.assertIsInstance(cmds[1], GetRelationshipCommand)
        self.assertIsInstance(cmds[2], GetRelationshipCommand)

    def test_parse_file_skips_blank_and_comment_lines(self):
        path = self._write_temp_file(
            "\n"
            "# header comment\n"
            "GET_RELATIONSHIP Arthur Son\n"
            "\n"
        )
        cmds = self.parser.parse_file(path)
        self.assertEqual(len(cmds), 1)

    def test_parse_file_not_found_raises(self):
        with self.assertRaises(FileNotFoundError):
            self.parser.parse_file("/nonexistent/path/file.txt")

    def test_parse_file_bad_line_includes_line_number(self):
        path = self._write_temp_file(
            "GET_RELATIONSHIP Arthur Son\n"
            "INVALID_COMMAND foo\n"
        )
        with self.assertRaises(ParseError) as ctx:
            self.parser.parse_file(path)
        self.assertIn("2", str(ctx.exception))   # line number should appear


if __name__ == "__main__":
    unittest.main()
