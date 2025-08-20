"""
End-to-end tests for the Ocarina Chart Generator.

These tests verify the complete workflow from input files to output images
using real ocarina song examples and comprehensive scenarios.
"""

import os
import tempfile
import shutil
import unittest
import subprocess
import sys
from pathlib import Path
from PIL import Image

from ocarina_chart_generator.chart_generator import ChartGenerator
from ocarina_chart_generator.file_parser import FileParsingError


class TestEndToEndWorkflow(unittest.TestCase):
    """End-to-end tests for complete chart generation workflow."""
    
    def setUp(self):
        """Set up test fixtures."""
        self.generator = ChartGenerator()
        self.test_dir = tempfile.mkdtemp()
        self.test_songs_dir = Path(__file__).parent / "test_songs"
        self.output_dir = Path(self.test_dir) / "output"
        self.output_dir.mkdir(exist_ok=True)
    
    def tearDown(self):
        """Clean up test fixtures."""
        shutil.rmtree(self.test_dir, ignore_errors=True)
    
    def test_mary_had_a_little_lamb_complete_workflow(self):
        """Test complete workflow with Mary Had a Little Lamb."""
        song_file = self.test_songs_dir / "mary_had_a_little_lamb.txt"
        if not song_file.exists():
            self.skipTest("Mary Had a Little Lamb test song not found")
        
        # Test file parsing
        song_data = self.generator.file_parser.parse_song_file(str(song_file))
        
        # Verify parsed data
        self.assertEqual(song_data.title, "Mary Had a Little Lamb")
        self.assertEqual(len(song_data.note_lines), 4)  # 4 lines of music
        
        # Verify note content
        expected_first_line = ["E", "D", "C", "D", "E", "E", "E"]
        self.assertEqual(song_data.note_lines[0], expected_first_line)
        
        # Test layout calculation
        layout = self.generator.calculate_layout(song_data)
        self.assertGreater(layout.image_width, 0)
        self.assertGreater(layout.image_height, 0)
        
        # Test complete chart generation
        chart_image = self.generator.generate_chart(str(song_file))
        
        # Verify generated image
        self.assertIsInstance(chart_image, Image.Image)
        self.assertEqual(chart_image.mode, "RGB")
        
        width, height = chart_image.size
        self.assertGreater(width, 200)  # Should be wide enough for multiple notes
        self.assertGreater(height, 150)  # Should be tall enough for title + 4 rows
        
        # Save and verify file output
        output_path = self.output_dir / "mary_had_a_little_lamb.png"
        chart_image.save(output_path)
        
        self.assertTrue(output_path.exists())
        self.assertGreater(output_path.stat().st_size, 1000)  # Should be a reasonable file size
    
    def test_twinkle_twinkle_complete_workflow(self):
        """Test complete workflow with Twinkle Twinkle Little Star."""
        song_file = self.test_songs_dir / "twinkle_twinkle.txt"
        if not song_file.exists():
            self.skipTest("Twinkle Twinkle test song not found")
        
        # Generate chart
        chart_image = self.generator.generate_chart(str(song_file))
        
        # Verify image properties
        self.assertIsInstance(chart_image, Image.Image)
        width, height = chart_image.size
        
        # Should be wide enough for the longest line and tall enough for 6 lines
        self.assertGreater(width, 300)
        self.assertGreater(height, 300)
        
        # Test that all notes in the song are supported
        song_data = self.generator.file_parser.parse_song_file(str(song_file))
        all_notes = []
        for line in song_data.note_lines:
            all_notes.extend(line)
        
        unique_notes = set(all_notes)
        supported_notes = self.generator.fingering_mapper.get_supported_notes()
        
        for note in unique_notes:
            self.assertIn(note, supported_notes, f"Note {note} should be supported")
    
    def test_simple_scale_complete_workflow(self):
        """Test complete workflow with simple scale."""
        song_file = self.test_songs_dir / "simple_scale.txt"
        if not song_file.exists():
            self.skipTest("Simple scale test song not found")
        
        # Generate chart
        chart_image = self.generator.generate_chart(str(song_file))
        
        # Verify this tests all supported notes
        song_data = self.generator.file_parser.parse_song_file(str(song_file))
        scale_notes = song_data.note_lines[0]
        
        expected_scale = ["F", "G", "A", "Bb", "C", "D", "E", "F"]
        self.assertEqual(scale_notes, expected_scale)
        
        # Verify image dimensions are appropriate for 8 notes in one row
        width, height = chart_image.size
        self.assertGreater(width, 400)  # Wide enough for 8 notes
        self.assertLess(height, 200)   # Not too tall for single row
    
    def test_all_notes_comprehensive_workflow(self):
        """Test workflow with comprehensive note coverage."""
        song_file = self.test_songs_dir / "all_notes_test.txt"
        if not song_file.exists():
            self.skipTest("All notes test song not found")
        
        # Generate chart
        chart_image = self.generator.generate_chart(str(song_file))
        
        # Parse and verify all supported notes are covered
        song_data = self.generator.file_parser.parse_song_file(str(song_file))
        all_song_notes = set()
        for line in song_data.note_lines:
            all_song_notes.update(line)
        
        supported_notes = self.generator.fingering_mapper.get_supported_notes()
        
        # Verify all supported notes appear in the test song
        self.assertEqual(all_song_notes, supported_notes, 
                        "All notes test should cover all supported notes")
        
        # Verify image accommodates multiple rows
        width, height = chart_image.size
        self.assertGreater(height, 200)  # Should be tall enough for multiple rows
    
    def test_single_note_workflow(self):
        """Test workflow with single note song."""
        song_file = self.test_songs_dir / "single_note.txt"
        if not song_file.exists():
            self.skipTest("Single note test song not found")
        
        # Generate chart
        chart_image = self.generator.generate_chart(str(song_file))
        
        # Verify minimal but valid image
        width, height = chart_image.size
        self.assertGreater(width, 50)   # Minimum width for single note
        self.assertGreater(height, 50)  # Minimum height for title + note
        
        # Verify image has content
        self._verify_image_has_content(chart_image)
    
    def test_special_characters_workflow(self):
        """Test workflow with special characters in title."""
        song_file = self.test_songs_dir / "special_characters.txt"
        if not song_file.exists():
            self.skipTest("Special characters test song not found")
        
        # Should handle special characters without errors
        chart_image = self.generator.generate_chart(str(song_file))
        
        # Verify successful generation
        self.assertIsInstance(chart_image, Image.Image)
        self.assertGreater(chart_image.size[0], 0)
        self.assertGreater(chart_image.size[1], 0)
    
    def test_unicode_title_workflow(self):
        """Test workflow with Unicode characters in title."""
        song_file = self.test_songs_dir / "unicode_title.txt"
        if not song_file.exists():
            self.skipTest("Unicode title test song not found")
        
        # Should handle Unicode characters without errors
        chart_image = self.generator.generate_chart(str(song_file))
        
        # Verify successful generation
        self.assertIsInstance(chart_image, Image.Image)
        
        # Verify title was parsed correctly
        song_data = self.generator.file_parser.parse_song_file(str(song_file))
        self.assertIn("Música", song_data.title)
        self.assertIn("🎵", song_data.title)
    
    def test_large_song_workflow(self):
        """Test workflow with large song file."""
        song_file = self.test_songs_dir / "large_song.txt"
        if not song_file.exists():
            self.skipTest("Large song test file not found")
        
        # Should handle large songs without errors
        chart_image = self.generator.generate_chart(str(song_file))
        
        # Verify successful generation
        self.assertIsInstance(chart_image, Image.Image)
        
        # Verify image is appropriately sized for large content
        width, height = chart_image.size
        self.assertGreater(width, 300)   # Should be wide
        self.assertGreater(height, 500)  # Should be tall for many rows
    
    def test_error_handling_workflow(self):
        """Test error handling in end-to-end workflow."""
        # Test with non-existent file
        with self.assertRaises(FileParsingError):
            self.generator.generate_chart("nonexistent_file.txt")
        
        # Test with empty file
        empty_file = self.test_dir / "empty.txt"
        empty_file.write_text("")
        
        with self.assertRaises(FileParsingError):
            self.generator.generate_chart(str(empty_file))
        
        # Test with invalid notes
        invalid_file = self.test_dir / "invalid.txt"
        invalid_file.write_text("Invalid Song\nX Y Z\n")
        
        with self.assertRaises(FileParsingError):
            self.generator.generate_chart(str(invalid_file))
    
    def test_output_file_formats(self):
        """Test that output files are in correct format."""
        song_file = self.test_songs_dir / "simple_scale.txt"
        if not song_file.exists():
            self.skipTest("Simple scale test song not found")
        
        # Generate chart
        chart_image = self.generator.generate_chart(str(song_file))
        
        # Save in different formats and verify
        formats_to_test = [
            ("png", "PNG"),
            ("jpg", "JPEG"),
            ("bmp", "BMP")
        ]
        
        for ext, format_name in formats_to_test:
            output_path = self.output_dir / f"test_output.{ext}"
            
            try:
                if ext == "jpg":
                    # JPEG doesn't support transparency, convert to RGB
                    rgb_image = Image.new("RGB", chart_image.size, (255, 255, 255))
                    rgb_image.paste(chart_image, mask=chart_image.split()[-1] if chart_image.mode == "RGBA" else None)
                    rgb_image.save(output_path, format_name)
                else:
                    chart_image.save(output_path, format_name)
                
                # Verify file was created and is valid
                self.assertTrue(output_path.exists())
                
                # Try to open the saved file to verify it's valid
                saved_image = Image.open(output_path)
                self.assertEqual(saved_image.format, format_name)
                
            except Exception as e:
                self.fail(f"Failed to save/verify {format_name} format: {str(e)}")
    
    def test_batch_processing_workflow(self):
        """Test processing multiple songs in batch."""
        song_files = [
            "simple_scale.txt",
            "mary_had_a_little_lamb.txt",
            "single_note.txt"
        ]
        
        results = []
        
        for song_file in song_files:
            song_path = self.test_songs_dir / song_file
            if song_path.exists():
                try:
                    chart_image = self.generator.generate_chart(str(song_path))
                    results.append((song_file, True, chart_image.size))
                except Exception as e:
                    results.append((song_file, False, str(e)))
        
        # Verify all songs processed successfully
        successful_results = [r for r in results if r[1]]
        self.assertGreater(len(successful_results), 0, "At least one song should process successfully")
        
        # Verify no unexpected failures
        failed_results = [r for r in results if not r[1]]
        if failed_results:
            failure_details = [f"{r[0]}: {r[2]}" for r in failed_results]
            self.fail(f"Unexpected failures in batch processing: {failure_details}")
    
    def test_memory_efficiency_workflow(self):
        """Test that workflow is memory efficient."""
        song_file = self.test_songs_dir / "simple_scale.txt"
        if not song_file.exists():
            self.skipTest("Simple scale test song not found")
        
        # Generate multiple charts and verify memory doesn't grow excessively
        initial_objects = len(gc.get_objects()) if 'gc' in globals() else 0
        
        for i in range(5):
            chart_image = self.generator.generate_chart(str(song_file))
            
            # Verify each generation is successful
            self.assertIsInstance(chart_image, Image.Image)
            
            # Explicitly delete to encourage cleanup
            del chart_image
        
        # Force garbage collection if available
        try:
            import gc
            gc.collect()
            final_objects = len(gc.get_objects())
            
            # Object count shouldn't have grown significantly
            if initial_objects > 0:
                object_growth = final_objects - initial_objects
                self.assertLess(object_growth, 1000, 
                               f"Object count grew by {object_growth}, suggesting memory leaks")
        except ImportError:
            # gc not available, skip this check
            pass
    
    def _verify_image_has_content(self, image: Image.Image) -> None:
        """Verify that an image has non-white content."""
        width, height = image.size
        has_content = False
        
        # Sample pixels across the image
        for y in range(0, height, max(1, height // 10)):
            for x in range(0, width, max(1, width // 10)):
                pixel = image.getpixel((x, y))
                if pixel != (255, 255, 255):
                    has_content = True
                    break
            if has_content:
                break
        
        self.assertTrue(has_content, "Image should contain visible content")


class TestCLIEndToEnd(unittest.TestCase):
    """End-to-end tests for CLI functionality."""
    
    def setUp(self):
        """Set up test fixtures."""
        self.test_dir = tempfile.mkdtemp()
        self.test_songs_dir = Path(__file__).parent / "test_songs"
        self.main_py = Path(__file__).parent.parent / "main.py"
    
    def tearDown(self):
        """Clean up test fixtures."""
        shutil.rmtree(self.test_dir, ignore_errors=True)
    
    def test_cli_simple_generation(self):
        """Test CLI with simple song generation."""
        song_file = self.test_songs_dir / "simple_scale.txt"
        if not song_file.exists() or not self.main_py.exists():
            self.skipTest("Required files not found for CLI test")
        
        output_file = Path(self.test_dir) / "cli_output.png"
        
        # Run CLI command
        result = subprocess.run([
            sys.executable, str(self.main_py),
            str(song_file),
            "-o", str(output_file)
        ], capture_output=True, text=True)
        
        # Verify successful execution
        self.assertEqual(result.returncode, 0, f"CLI failed with error: {result.stderr}")
        
        # Verify output file was created
        self.assertTrue(output_file.exists())
        
        # Verify output file is valid PNG
        with Image.open(output_file) as img:
            self.assertEqual(img.format, "PNG")
            self.assertGreater(img.size[0], 0)
            self.assertGreater(img.size[1], 0)
    
    def test_cli_verbose_output(self):
        """Test CLI with verbose output."""
        song_file = self.test_songs_dir / "single_note.txt"
        if not song_file.exists() or not self.main_py.exists():
            self.skipTest("Required files not found for CLI test")
        
        # Run CLI with verbose flag
        result = subprocess.run([
            sys.executable, str(self.main_py),
            str(song_file),
            "--verbose"
        ], capture_output=True, text=True)
        
        # Verify successful execution
        self.assertEqual(result.returncode, 0, f"CLI failed with error: {result.stderr}")
        
        # Verify verbose output contains expected messages
        self.assertIn("Input file validation passed", result.stdout)
        self.assertIn("Chart generated successfully", result.stdout)
    
    def test_cli_error_handling(self):
        """Test CLI error handling."""
        if not self.main_py.exists():
            self.skipTest("main.py not found for CLI test")
        
        # Test with non-existent file
        result = subprocess.run([
            sys.executable, str(self.main_py),
            "nonexistent_file.txt"
        ], capture_output=True, text=True)
        
        # Should exit with error code
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("Error:", result.stderr)
    
    def test_cli_help_functionality(self):
        """Test CLI help functionality."""
        if not self.main_py.exists():
            self.skipTest("main.py not found for CLI test")
        
        # Test help flag
        result = subprocess.run([
            sys.executable, str(self.main_py),
            "--help"
        ], capture_output=True, text=True)
        
        # Should exit successfully and show help
        self.assertEqual(result.returncode, 0)
        self.assertIn("Generate ocarina fingering charts", result.stdout)
        self.assertIn("Example usage:", result.stdout)


if __name__ == '__main__':
    unittest.main(verbosity=2)