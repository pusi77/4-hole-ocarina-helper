"""
Tests for B to Bb conversion functionality.

These tests verify that 'B' notes are automatically converted to 'Bb'
since the 4-hole ocarina doesn't have a natural B note.
"""

import tempfile
import os
import unittest
from ocarina_chart_generator.file_parser import FileParser
from ocarina_chart_generator.chart_generator import ChartGenerator


class TestBToBbConversion(unittest.TestCase):
    """Test B to Bb conversion functionality."""
    
    def setUp(self):
        """Set up test fixtures."""
        self.parser = FileParser()
        self.generator = ChartGenerator()
        self.temp_dir = tempfile.mkdtemp()
    
    def tearDown(self):
        """Clean up test fixtures."""
        import shutil
        shutil.rmtree(self.temp_dir, ignore_errors=True)
    
    def _create_temp_file(self, content: str) -> str:
        """Helper method to create a temporary file with given content."""
        temp_file = tempfile.NamedTemporaryFile(mode='w', delete=False, dir=self.temp_dir)
        temp_file.write(content)
        temp_file.close()
        return temp_file.name
    
    def test_single_b_conversion(self):
        """Test that a single B note is converted to Bb."""
        content = """Test Song with B
B"""
        filepath = self._create_temp_file(content)
        
        song_data = self.parser.parse_song_file(filepath)
        
        self.assertEqual(song_data.title, "Test Song with B")
        self.assertEqual(len(song_data.note_lines), 1)
        self.assertEqual(song_data.note_lines[0], ["Bb"])
    
    def test_multiple_b_conversion(self):
        """Test that multiple B notes are converted to Bb."""
        content = """Song with Multiple B Notes
F G A B C D E B"""
        filepath = self._create_temp_file(content)
        
        song_data = self.parser.parse_song_file(filepath)
        
        expected_notes = ["F", "G", "A", "Bb", "C", "D", "E", "Bb"]
        self.assertEqual(song_data.note_lines[0], expected_notes)
    
    def test_b_conversion_multiple_lines(self):
        """Test B conversion across multiple lines."""
        content = """Multi-line Song with B
F G A B
B C D E
F B G B"""
        filepath = self._create_temp_file(content)
        
        song_data = self.parser.parse_song_file(filepath)
        
        expected_lines = [
            ["F", "G", "A", "Bb"],
            ["Bb", "C", "D", "E"],
            ["F", "Bb", "G", "Bb"]
        ]
        self.assertEqual(song_data.note_lines, expected_lines)
    
    def test_bb_unchanged(self):
        """Test that existing Bb notes are unchanged."""
        content = """Song with Bb
F G A Bb C D E"""
        filepath = self._create_temp_file(content)
        
        song_data = self.parser.parse_song_file(filepath)
        
        expected_notes = ["F", "G", "A", "Bb", "C", "D", "E"]
        self.assertEqual(song_data.note_lines[0], expected_notes)
    
    def test_mixed_b_and_bb(self):
        """Test mixing B and Bb in the same song."""
        content = """Mixed B and Bb Song
F G A B Bb C D E
B Bb B Bb"""
        filepath = self._create_temp_file(content)
        
        song_data = self.parser.parse_song_file(filepath)
        
        expected_lines = [
            ["F", "G", "A", "Bb", "Bb", "C", "D", "E"],
            ["Bb", "Bb", "Bb", "Bb"]
        ]
        self.assertEqual(song_data.note_lines, expected_lines)
    
    def test_case_sensitive_b_conversion(self):
        """Test that only uppercase B is converted (lowercase b should still be invalid)."""
        content = """Case Sensitive Test
F G A b C D E"""
        filepath = self._create_temp_file(content)
        
        # Lowercase 'b' should still be invalid
        with self.assertRaises(Exception) as context:
            self.parser.parse_song_file(filepath)
        
        self.assertIn("Invalid note", str(context.exception))
    
    def test_b_conversion_in_chart_generation(self):
        """Test that B conversion works in complete chart generation."""
        content = """Chart Generation Test with B
F G A B C D E F
B A G F"""
        filepath = self._create_temp_file(content)
        
        # Should complete without errors
        chart_image = self.generator.generate_chart(filepath)
        
        # Verify image was created
        self.assertIsNotNone(chart_image)
        self.assertGreater(chart_image.size[0], 0)
        self.assertGreater(chart_image.size[1], 0)
    
    def test_convert_note_method_directly(self):
        """Test the _convert_note method directly."""
        # Test B conversion
        self.assertEqual(self.parser._convert_note('B'), 'Bb')
        
        # Test other notes unchanged
        notes_to_test = ['F', 'G', 'A', 'Bb', 'C', 'D', 'E']
        for note in notes_to_test:
            self.assertEqual(self.parser._convert_note(note), note)
        
        # Test invalid notes unchanged (they'll be caught by validation)
        self.assertEqual(self.parser._convert_note('X'), 'X')
        self.assertEqual(self.parser._convert_note('b'), 'b')  # lowercase
    
    def test_error_message_includes_conversion_info(self):
        """Test that error messages mention the B to Bb conversion."""
        content = """Invalid Note Test
F G A X"""  # X is invalid
        filepath = self._create_temp_file(content)
        
        with self.assertRaises(Exception) as context:
            self.parser.parse_song_file(filepath)
        
        error_msg = str(context.exception)
        self.assertIn("Note: 'B' is automatically converted to 'Bb'", error_msg)
    
    def test_legend_of_zelda_song_of_time_example(self):
        """Test with a real example that might use B notes."""
        # This simulates a song that might have B notes in the original
        content = """The Legend of Zelda - Song of Time
A F A F A F
D B D B D B
A F A F A F"""
        filepath = self._create_temp_file(content)
        
        song_data = self.parser.parse_song_file(filepath)
        
        # Verify B notes were converted to Bb
        expected_lines = [
            ["A", "F", "A", "F", "A", "F"],
            ["D", "Bb", "D", "Bb", "D", "Bb"],
            ["A", "F", "A", "F", "A", "F"]
        ]
        self.assertEqual(song_data.note_lines, expected_lines)
        
        # Verify complete chart generation works
        chart_image = self.generator.generate_chart(filepath)
        self.assertIsNotNone(chart_image)


if __name__ == '__main__':
    unittest.main(verbosity=2)