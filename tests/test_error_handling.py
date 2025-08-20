"""
Minimal error handling tests that don't consume excessive memory.
"""

import os
import tempfile
import unittest
from unittest.mock import patch, MagicMock
import shutil

from ocarina_chart_generator.file_parser import FileParser, FileParsingError
from ocarina_chart_generator.chart_generator import ChartGenerator
from ocarina_chart_generator.models import SongData


class TestMinimalErrorHandling(unittest.TestCase):
    """Minimal error handling tests."""
    
    def setUp(self):
        """Set up test fixtures."""
        self.parser = FileParser()
        self.generator = ChartGenerator()
        self.temp_dir = tempfile.mkdtemp()
    
    def tearDown(self):
        """Clean up test fixtures."""
        shutil.rmtree(self.temp_dir, ignore_errors=True)
    
    def _create_temp_file(self, content: str) -> str:
        """Helper method to create a temporary file with given content."""
        temp_file = tempfile.NamedTemporaryFile(mode='w', delete=False, dir=self.temp_dir)
        temp_file.write(content)
        temp_file.close()
        return temp_file.name
    
    def test_file_not_found_error(self):
        """Test that file not found errors have clear messages."""
        nonexistent_file = os.path.join(self.temp_dir, "nonexistent.txt")
        
        with self.assertRaises(FileParsingError) as context:
            self.parser.parse_song_file(nonexistent_file)
        
        error_msg = str(context.exception)
        self.assertIn("Input file does not exist", error_msg)
        self.assertIn(nonexistent_file, error_msg)
    
    def test_empty_file_error(self):
        """Test that empty file errors provide format guidance."""
        filepath = self._create_temp_file("")
        
        with self.assertRaises(FileParsingError) as context:
            self.parser.parse_song_file(filepath)
        
        error_msg = str(context.exception)
        self.assertIn("Input file is empty", error_msg)
        self.assertIn("Expected format", error_msg)
    
    def test_invalid_note_error(self):
        """Test that invalid notes provide detailed error information."""
        content = """Song With Invalid Note
F G X A Bb"""
        filepath = self._create_temp_file(content)
        
        with self.assertRaises(FileParsingError) as context:
            self.parser.parse_song_file(filepath)
        
        error_msg = str(context.exception)
        self.assertIn("Invalid note 'X'", error_msg)
        self.assertIn("line 2, position 3", error_msg)
        self.assertIn("Valid notes are:", error_msg)
    
    def test_song_data_validation(self):
        """Test validation of song data integrity."""
        # Test None song data
        with self.assertRaises(ValueError) as context:
            self.generator._validate_song_data_integrity(None)
        self.assertIn("Song data is None", str(context.exception))
        
        # Test empty title
        song_data = SongData(title="", note_lines=[["F"]])
        with self.assertRaises(ValueError) as context:
            self.generator._validate_song_data_integrity(song_data)
        self.assertIn("Song title is empty", str(context.exception))
        
        # Test no note lines
        song_data = SongData(title="Test", note_lines=[])
        with self.assertRaises(ValueError) as context:
            self.generator._validate_song_data_integrity(song_data)
        self.assertIn("Song contains no note lines", str(context.exception))
    
    def test_size_limits(self):
        """Test validation of size limits."""
        # Test title too long
        long_title = "A" * 1001
        song_data = SongData(title=long_title, note_lines=[["F"]])
        with self.assertRaises(ValueError) as context:
            self.generator._validate_song_data_integrity(song_data)
        self.assertIn("Song title is too long", str(context.exception))
        
        # Test too many notes per line
        long_line = ["F"] * 51
        song_data = SongData(title="Test", note_lines=[long_line])
        with self.assertRaises(ValueError) as context:
            self.generator._validate_song_data_integrity(song_data)
        self.assertIn("Line 1 has too many notes", str(context.exception))
    
    def test_unsupported_notes(self):
        """Test validation of unsupported notes."""
        song_data = SongData(title="Test", note_lines=[["F", "X", "Y", "G"]])
        
        with self.assertRaises(ValueError) as context:
            self.generator._validate_song_notes(song_data)
        
        error_msg = str(context.exception)
        self.assertIn("Unsupported notes found: ['X', 'Y']", error_msg)
        self.assertIn("Supported notes are:", error_msg)
    
    def test_layout_calculation_errors(self):
        """Test error handling in layout calculations."""
        # Test with invalid song data
        with self.assertRaises(ValueError):
            self.generator.calculate_layout(SongData(title="Test", note_lines=[]))
    
    def test_image_validation_errors(self):
        """Test validation of generated images using mocks."""
        # Test None image
        with self.assertRaises(RuntimeError) as context:
            self.generator._validate_generated_image(None)
        self.assertIn("Generated image is None", str(context.exception))
        
        # Test invalid object type
        with self.assertRaises(RuntimeError) as context:
            self.generator._validate_generated_image("not an image")
        self.assertIn("Generated object is not a PIL Image", str(context.exception))


if __name__ == '__main__':
    unittest.main()