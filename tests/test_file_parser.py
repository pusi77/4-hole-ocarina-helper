"""
Unit tests for the FileParser class.

Tests cover various input formats, edge cases, and error conditions
to ensure robust file parsing functionality.
"""

import os
import tempfile
import unittest
from unittest.mock import patch, mock_open

from ocarina_chart_generator.file_parser import FileParser, FileParsingError
from ocarina_chart_generator.models import SongData


class TestFileParser(unittest.TestCase):
    """Test cases for FileParser class."""
    
    def setUp(self):
        """Set up test fixtures."""
        self.parser = FileParser()
        self.temp_dir = tempfile.mkdtemp()
    
    def tearDown(self):
        """Clean up test fixtures."""
        # Clean up any temporary files
        import shutil
        shutil.rmtree(self.temp_dir, ignore_errors=True)
    
    def _create_temp_file(self, content: str) -> str:
        """Helper method to create a temporary file with given content."""
        temp_file = tempfile.NamedTemporaryFile(mode='w', delete=False, dir=self.temp_dir)
        temp_file.write(content)
        temp_file.close()
        return temp_file.name
    
    def test_parse_valid_song_file(self):
        """Test parsing a valid song file with title and notes."""
        content = """Zelda's Lullaby
F G A
A Bb C D
E F"""
        filepath = self._create_temp_file(content)
        
        result = self.parser.parse_song_file(filepath)
        
        self.assertIsInstance(result, SongData)
        self.assertEqual(result.title, "Zelda's Lullaby")
        self.assertEqual(len(result.note_lines), 3)
        self.assertEqual(result.note_lines[0], ['F', 'G', 'A'])
        self.assertEqual(result.note_lines[1], ['A', 'Bb', 'C', 'D'])
        self.assertEqual(result.note_lines[2], ['E', 'F'])
    
    def test_parse_single_line_song(self):
        """Test parsing a song with just title and one line of notes."""
        content = """Simple Song
C D E F"""
        filepath = self._create_temp_file(content)
        
        result = self.parser.parse_song_file(filepath)
        
        self.assertEqual(result.title, "Simple Song")
        self.assertEqual(len(result.note_lines), 1)
        self.assertEqual(result.note_lines[0], ['C', 'D', 'E', 'F'])
    
    def test_parse_file_with_empty_lines(self):
        """Test parsing a file that contains empty lines (should be ignored)."""
        content = """Song With Spaces

F G A

Bb C D

E F

"""
        filepath = self._create_temp_file(content)
        
        result = self.parser.parse_song_file(filepath)
        
        self.assertEqual(result.title, "Song With Spaces")
        self.assertEqual(len(result.note_lines), 3)
        self.assertEqual(result.note_lines[0], ['F', 'G', 'A'])
        self.assertEqual(result.note_lines[1], ['Bb', 'C', 'D'])
        self.assertEqual(result.note_lines[2], ['E', 'F'])
    
    def test_parse_file_with_extra_whitespace(self):
        """Test parsing a file with extra whitespace around notes."""
        content = """  Whitespace Song  
  F   G    A  
Bb  C     D   E
   F   """
        filepath = self._create_temp_file(content)
        
        result = self.parser.parse_song_file(filepath)
        
        self.assertEqual(result.title, "Whitespace Song")
        self.assertEqual(len(result.note_lines), 3)
        self.assertEqual(result.note_lines[0], ['F', 'G', 'A'])
        self.assertEqual(result.note_lines[1], ['Bb', 'C', 'D', 'E'])
        self.assertEqual(result.note_lines[2], ['F'])
    
    def test_file_not_found_error(self):
        """Test error handling when file doesn't exist."""
        nonexistent_file = os.path.join(self.temp_dir, "nonexistent.txt")
        
        with self.assertRaises(FileParsingError) as context:
            self.parser.parse_song_file(nonexistent_file)
        
        self.assertIn("Input file does not exist", str(context.exception))
        self.assertIn(nonexistent_file, str(context.exception))
    
    def test_directory_instead_of_file_error(self):
        """Test error handling when path points to a directory."""
        with self.assertRaises(FileParsingError) as context:
            self.parser.parse_song_file(self.temp_dir)
        
        self.assertIn("Path is not a file", str(context.exception))
    
    def test_empty_file_error(self):
        """Test error handling for completely empty files."""
        filepath = self._create_temp_file("")
        
        with self.assertRaises(FileParsingError) as context:
            self.parser.parse_song_file(filepath)
        
        error_msg = str(context.exception)
        self.assertIn("Input file is empty", error_msg)
        self.assertIn("Expected format", error_msg)
    
    def test_whitespace_only_file_error(self):
        """Test error handling for files with only whitespace."""
        filepath = self._create_temp_file("   \n\n  \t  \n")
        
        with self.assertRaises(FileParsingError) as context:
            self.parser.parse_song_file(filepath)
        
        self.assertIn("Input file is empty", str(context.exception))
    
    def test_title_only_file_error(self):
        """Test error handling for files with only a title."""
        filepath = self._create_temp_file("Just A Title")
        
        with self.assertRaises(FileParsingError) as context:
            self.parser.parse_song_file(filepath)
        
        error_msg = str(context.exception)
        self.assertIn("must contain at least a title and one line of notes", error_msg)
    
    def test_title_with_empty_note_lines_error(self):
        """Test error handling when all note lines are empty."""
        content = """Title
   
  
"""
        filepath = self._create_temp_file(content)
        
        with self.assertRaises(FileParsingError) as context:
            self.parser.parse_song_file(filepath)
        
        # The file has a title and empty lines after it, so it should trigger the "No valid note sequences" error
        self.assertIn("No valid note sequences found", str(context.exception))
    
    def test_invalid_note_error(self):
        """Test error handling for invalid notes."""
        content = """Song With Invalid Note
F G X A"""
        filepath = self._create_temp_file(content)
        
        with self.assertRaises(FileParsingError) as context:
            self.parser.parse_song_file(filepath)
        
        error_msg = str(context.exception)
        self.assertIn("Invalid note 'X'", error_msg)
        self.assertIn("line 2, position 3", error_msg)
        self.assertIn("Valid notes are:", error_msg)
    
    def test_invalid_note_multiple_lines_error(self):
        """Test error reporting for invalid notes in different lines."""
        content = """Multi Line Invalid
F G A
Bb Y C D"""
        filepath = self._create_temp_file(content)
        
        with self.assertRaises(FileParsingError) as context:
            self.parser.parse_song_file(filepath)
        
        error_msg = str(context.exception)
        self.assertIn("Invalid note 'Y'", error_msg)
        self.assertIn("line 3, position 2", error_msg)
    
    def test_case_sensitive_notes(self):
        """Test that note validation is case-sensitive."""
        content = """Case Test
f g a bb"""  # lowercase notes should be invalid
        filepath = self._create_temp_file(content)
        
        with self.assertRaises(FileParsingError) as context:
            self.parser.parse_song_file(filepath)
        
        self.assertIn("Invalid note 'f'", str(context.exception))
    
    def test_all_valid_notes(self):
        """Test parsing with all valid notes."""
        content = """All Notes
F G A Bb C D E F"""
        filepath = self._create_temp_file(content)
        
        result = self.parser.parse_song_file(filepath)
        
        self.assertEqual(result.title, "All Notes")
        self.assertEqual(len(result.note_lines), 1)
        self.assertEqual(result.note_lines[0], ['F', 'G', 'A', 'Bb', 'C', 'D', 'E', 'F'])
    
    @patch('os.path.isfile', return_value=True)
    @patch('os.path.exists', return_value=True)
    @patch('builtins.open', side_effect=IOError("Permission denied"))
    def test_file_read_error(self, mock_file, mock_exists, mock_isfile):
        """Test error handling for file read errors."""
        with self.assertRaises(FileParsingError) as context:
            self.parser.parse_song_file("some_file.txt")
        
        error_msg = str(context.exception)
        self.assertIn("Error reading file", error_msg)
        self.assertIn("Permission denied", error_msg)
    
    def test_validate_note_method(self):
        """Test the validate_note method directly."""
        # Valid notes
        for note in ['F', 'G', 'A', 'Bb', 'C', 'D', 'E']:
            self.assertTrue(self.parser.validate_note(note))
        
        # Invalid notes
        invalid_notes = ['f', 'g', 'X', 'H', 'B', 'bb', '1', '', 'FF']
        for note in invalid_notes:
            self.assertFalse(self.parser.validate_note(note))
    
    def test_validate_notes_method(self):
        """Test the validate_notes method directly."""
        # All valid notes
        valid_notes = ['F', 'G', 'A', 'Bb']
        self.assertTrue(self.parser.validate_notes(valid_notes))
        
        # Mix of valid and invalid notes
        mixed_notes = ['F', 'G', 'X', 'A']
        self.assertFalse(self.parser.validate_notes(mixed_notes))
        
        # Empty list
        self.assertTrue(self.parser.validate_notes([]))
    
    def test_long_song_title(self):
        """Test parsing with a very long song title."""
        long_title = "A" * 200  # Very long title
        content = f"""{long_title}
F G A"""
        filepath = self._create_temp_file(content)
        
        result = self.parser.parse_song_file(filepath)
        
        self.assertEqual(result.title, long_title)
        self.assertEqual(result.note_lines[0], ['F', 'G', 'A'])
    
    def test_unicode_title(self):
        """Test parsing with unicode characters in title."""
        unicode_title = "Song with émojis 🎵 and ñotes"
        content = f"""{unicode_title}
F G A"""
        filepath = self._create_temp_file(content)
        
        result = self.parser.parse_song_file(filepath)
        
        self.assertEqual(result.title, unicode_title)


if __name__ == '__main__':
    unittest.main()