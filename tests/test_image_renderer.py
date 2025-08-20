"""
Unit tests for the ImageRenderer class.

Tests the image rendering functionality including circle drawing, text rendering,
and image creation for ocarina fingering charts.
"""

import unittest
import tempfile
import os
from PIL import Image, ImageDraw
from ocarina_chart_generator.image_renderer import ImageRenderer
from ocarina_chart_generator.models import LayoutInfo


class TestImageRenderer(unittest.TestCase):
    """Test cases for the ImageRenderer class."""
    
    def setUp(self):
        """Set up test fixtures with sample layout info."""
        self.layout_info = LayoutInfo(
            image_width=400,
            image_height=300,
            title_position=(200, 30),
            note_spacing=60,
            row_spacing=80,
            diagram_size=40
        )
        self.renderer = ImageRenderer(self.layout_info)
    
    def test_init(self):
        """Test ImageRenderer initialization."""
        self.assertEqual(self.renderer.layout_info, self.layout_info)
        self.assertEqual(self.renderer.circle_radius, 10)  # diagram_size // 4
        self.assertEqual(self.renderer.font_size, 14)
        self.assertEqual(self.renderer.title_font_size, 18)
        self.assertEqual(self.renderer.background_color, "white")
        self.assertEqual(self.renderer.circle_fill_color, "black")
        self.assertEqual(self.renderer.circle_outline_color, "black")
        self.assertEqual(self.renderer.text_color, "black")
    
    def test_create_image(self):
        """Test image creation with correct dimensions and background."""
        image = self.renderer.create_image()
        
        self.assertIsInstance(image, Image.Image)
        self.assertEqual(image.size, (400, 300))
        self.assertEqual(image.mode, "RGB")
        
        # Check that the image has a white background
        # Sample a few pixels to verify background color
        self.assertEqual(image.getpixel((0, 0)), (255, 255, 255))
        self.assertEqual(image.getpixel((200, 150)), (255, 255, 255))
    
    def test_render_fingering_diagram_all_covered(self):
        """Test rendering fingering diagram with all holes covered (note F)."""
        image = self.renderer.create_image()
        pattern = [True, True, True, True]  # All holes covered
        position = (50, 50)
        
        # Should not raise any exceptions
        self.renderer.render_fingering_diagram(image, pattern, position)
        
        # Verify that circles were drawn by checking that some pixels are no longer white
        # Check the approximate center of where circles should be
        circle_centers = [
            (55, 55),  # top_left circle center (approximate)
            (80, 55),  # top_right circle center
            (55, 80),  # bottom_left circle center
            (80, 80)   # bottom_right circle center
        ]
        
        for center in circle_centers:
            pixel = image.getpixel(center)
            # Should be black (filled) or have black outline, not pure white
            self.assertNotEqual(pixel, (255, 255, 255))
    
    def test_render_fingering_diagram_all_open(self):
        """Test rendering fingering diagram with all holes open (high F)."""
        image = self.renderer.create_image()
        pattern = [False, False, False, False]  # All holes open
        position = (50, 50)
        
        # Should not raise any exceptions
        self.renderer.render_fingering_diagram(image, pattern, position)
        
        # For open circles, we should see outlines but white centers
        # This is harder to test precisely, but we can verify the method completes
        self.assertIsInstance(image, Image.Image)
    
    def test_render_fingering_diagram_mixed_pattern(self):
        """Test rendering fingering diagram with mixed covered/open holes."""
        image = self.renderer.create_image()
        pattern = [True, False, True, False]  # Alternating pattern (note A)
        position = (100, 100)
        
        # Should not raise any exceptions
        self.renderer.render_fingering_diagram(image, pattern, position)
        self.assertIsInstance(image, Image.Image)
    
    def test_render_fingering_diagram_invalid_pattern(self):
        """Test that invalid patterns raise appropriate errors."""
        image = self.renderer.create_image()
        
        # Test pattern with wrong number of holes
        with self.assertRaises(ValueError) as context:
            self.renderer.render_fingering_diagram(image, [True, True], (50, 50))
        
        self.assertIn("Pattern must have exactly 4 holes", str(context.exception))
        
        # Test empty pattern
        with self.assertRaises(ValueError):
            self.renderer.render_fingering_diagram(image, [], (50, 50))
        
        # Test pattern with too many holes
        with self.assertRaises(ValueError):
            self.renderer.render_fingering_diagram(image, [True] * 6, (50, 50))
    
    def test_render_note_label(self):
        """Test rendering note labels."""
        image = self.renderer.create_image()
        
        # Test various note labels
        notes_to_test = ["F", "G", "A", "Bb", "C", "D", "E"]
        
        for i, note in enumerate(notes_to_test):
            position = (50 + i * 30, 200)
            # Should not raise any exceptions
            self.renderer.render_note_label(image, note, position)
        
        self.assertIsInstance(image, Image.Image)
    
    def test_render_note_label_positioning(self):
        """Test that note labels are positioned correctly."""
        image = self.renderer.create_image()
        note = "A"
        position = (100, 100)
        
        # Get image state before drawing
        pixels_before = list(image.getdata())
        
        self.renderer.render_note_label(image, note, position)
        
        # Get image state after drawing
        pixels_after = list(image.getdata())
        
        # Should have changed some pixels (text was drawn)
        self.assertNotEqual(pixels_before, pixels_after)
    
    def test_render_title(self):
        """Test rendering song titles."""
        image = self.renderer.create_image()
        title = "Test Song Title"
        position = (200, 50)
        
        # Get image state before drawing
        pixels_before = list(image.getdata())
        
        self.renderer.render_title(image, title, position)
        
        # Get image state after drawing
        pixels_after = list(image.getdata())
        
        # Should have changed some pixels (title was drawn)
        self.assertNotEqual(pixels_before, pixels_after)
    
    def test_render_title_empty_string(self):
        """Test rendering empty title."""
        image = self.renderer.create_image()
        title = ""
        position = (200, 50)
        
        # Should not raise any exceptions
        self.renderer.render_title(image, title, position)
        self.assertIsInstance(image, Image.Image)
    
    def test_render_title_long_string(self):
        """Test rendering very long title."""
        image = self.renderer.create_image()
        title = "This is a very long song title that might extend beyond normal boundaries"
        position = (200, 50)
        
        # Should not raise any exceptions
        self.renderer.render_title(image, title, position)
        self.assertIsInstance(image, Image.Image)
    
    def test_save_image(self):
        """Test saving images to file."""
        image = self.renderer.create_image()
        
        # Use temporary file for testing
        with tempfile.NamedTemporaryFile(suffix='.png', delete=False) as tmp_file:
            tmp_path = tmp_file.name
        
        try:
            # Should not raise any exceptions
            self.renderer.save_image(image, tmp_path)
            
            # Verify file was created and is a valid PNG
            self.assertTrue(os.path.exists(tmp_path))
            
            # Try to open the saved image to verify it's valid
            saved_image = Image.open(tmp_path)
            self.assertEqual(saved_image.size, (400, 300))
            self.assertEqual(saved_image.format, 'PNG')
            
        finally:
            # Clean up temporary file
            if os.path.exists(tmp_path):
                os.unlink(tmp_path)
    
    def test_save_image_invalid_path(self):
        """Test saving image to invalid path raises appropriate error."""
        image = self.renderer.create_image()
        invalid_path = "/nonexistent/directory/test.png"
        
        with self.assertRaises(IOError) as context:
            self.renderer.save_image(image, filepath=invalid_path)
        
        # Should fail either on directory creation or image saving
        error_msg = str(context.exception)
        self.assertTrue(
            "Failed to create output directory" in error_msg or "Failed to save image" in error_msg,
            f"Unexpected error message: {error_msg}"
        )
    
    def test_generate_filename_basic(self):
        """Test basic filename generation from song title."""
        title = "My Test Song"
        expected = "My_Test_Song.png"
        
        with tempfile.TemporaryDirectory() as temp_dir:
            result = self.renderer.generate_filename(title, temp_dir)
            expected_path = os.path.join(temp_dir, expected)
            self.assertEqual(result, expected_path)
    
    def test_generate_filename_sanitization(self):
        """Test filename sanitization for invalid characters."""
        # Test various invalid filename characters
        title = 'Song<>:"/\\|?*Title'
        expected = "Song_Title.png"
        
        with tempfile.TemporaryDirectory() as temp_dir:
            result = self.renderer.generate_filename(title, temp_dir)
            expected_path = os.path.join(temp_dir, expected)
            self.assertEqual(result, expected_path)
    
    def test_generate_filename_multiple_spaces(self):
        """Test filename generation with multiple spaces and underscores."""
        title = "Song   With    Multiple     Spaces"
        expected = "Song_With_Multiple_Spaces.png"
        
        with tempfile.TemporaryDirectory() as temp_dir:
            result = self.renderer.generate_filename(title, temp_dir)
            expected_path = os.path.join(temp_dir, expected)
            self.assertEqual(result, expected_path)
    
    def test_generate_filename_empty_title(self):
        """Test filename generation with empty or whitespace-only title."""
        titles = ["", "   ", "___", "   ___   "]
        expected = "ocarina_chart.png"
        
        for title in titles:
            with tempfile.TemporaryDirectory() as temp_dir:
                result = self.renderer.generate_filename(title, temp_dir)
                expected_path = os.path.join(temp_dir, expected)
                self.assertEqual(result, expected_path)
    
    def test_generate_filename_conflict_handling(self):
        """Test filename conflict resolution with number suffixes."""
        title = "Test Song"
        
        with tempfile.TemporaryDirectory() as temp_dir:
            # Create the first file
            first_path = os.path.join(temp_dir, "Test_Song.png")
            with open(first_path, 'w') as f:
                f.write("test")
            
            # Generate filename should return the next available name
            result = self.renderer.generate_filename(title, temp_dir)
            expected_path = os.path.join(temp_dir, "Test_Song_1.png")
            self.assertEqual(result, expected_path)
            
            # Create the second file and test again
            with open(expected_path, 'w') as f:
                f.write("test")
            
            result2 = self.renderer.generate_filename(title, temp_dir)
            expected_path2 = os.path.join(temp_dir, "Test_Song_2.png")
            self.assertEqual(result2, expected_path2)
    
    def test_save_image_with_song_title(self):
        """Test saving image using song title for filename generation."""
        image = self.renderer.create_image()
        title = "Test Song"
        
        with tempfile.TemporaryDirectory() as temp_dir:
            result_path = self.renderer.save_image(image, song_title=title, output_dir=temp_dir)
            expected_path = os.path.join(temp_dir, "Test_Song.png")
            
            self.assertEqual(result_path, expected_path)
            self.assertTrue(os.path.exists(result_path))
            
            # Verify it's a valid PNG
            saved_image = Image.open(result_path)
            self.assertEqual(saved_image.format, 'PNG')
            self.assertEqual(saved_image.size, (400, 300))
    
    def test_save_image_with_filepath(self):
        """Test saving image using explicit filepath."""
        image = self.renderer.create_image()
        
        with tempfile.NamedTemporaryFile(suffix='.png', delete=False) as tmp_file:
            tmp_path = tmp_file.name
        
        try:
            result_path = self.renderer.save_image(image, filepath=tmp_path)
            
            self.assertEqual(result_path, tmp_path)
            self.assertTrue(os.path.exists(tmp_path))
            
            # Verify it's a valid PNG
            saved_image = Image.open(tmp_path)
            self.assertEqual(saved_image.format, 'PNG')
            
        finally:
            if os.path.exists(tmp_path):
                os.unlink(tmp_path)
    
    def test_save_image_no_parameters(self):
        """Test that save_image raises error when neither filepath nor song_title provided."""
        image = self.renderer.create_image()
        
        with self.assertRaises(ValueError) as context:
            self.renderer.save_image(image)
        
        self.assertIn("Either filepath or song_title must be provided", str(context.exception))
    
    def test_save_image_directory_creation(self):
        """Test that save_image creates output directory if it doesn't exist."""
        image = self.renderer.create_image()
        
        with tempfile.TemporaryDirectory() as temp_dir:
            nested_dir = os.path.join(temp_dir, "nested", "directory")
            filepath = os.path.join(nested_dir, "test.png")
            
            # Directory doesn't exist yet
            self.assertFalse(os.path.exists(nested_dir))
            
            result_path = self.renderer.save_image(image, filepath=filepath)
            
            # Directory should be created and file should exist
            self.assertTrue(os.path.exists(nested_dir))
            self.assertTrue(os.path.exists(result_path))
            self.assertEqual(result_path, filepath)
    
    def test_save_chart_success(self):
        """Test save_chart method with success confirmation."""
        image = self.renderer.create_image()
        title = "Chart Test Song"
        
        with tempfile.TemporaryDirectory() as temp_dir:
            result_path = self.renderer.save_chart(image, title, temp_dir)
            expected_path = os.path.join(temp_dir, "Chart_Test_Song.png")
            
            self.assertEqual(result_path, expected_path)
            self.assertTrue(os.path.exists(result_path))
            
            # Verify file has content
            file_size = os.path.getsize(result_path)
            self.assertGreater(file_size, 0)
            
            # Verify it's a valid PNG
            saved_image = Image.open(result_path)
            self.assertEqual(saved_image.format, 'PNG')
    
    def test_save_chart_with_conflict(self):
        """Test save_chart handles filename conflicts correctly."""
        image = self.renderer.create_image()
        title = "Conflict Test"
        
        with tempfile.TemporaryDirectory() as temp_dir:
            # Save first chart
            result_path1 = self.renderer.save_chart(image, title, temp_dir)
            expected_path1 = os.path.join(temp_dir, "Conflict_Test.png")
            self.assertEqual(result_path1, expected_path1)
            
            # Save second chart with same title
            result_path2 = self.renderer.save_chart(image, title, temp_dir)
            expected_path2 = os.path.join(temp_dir, "Conflict_Test_1.png")
            self.assertEqual(result_path2, expected_path2)
            
            # Both files should exist
            self.assertTrue(os.path.exists(result_path1))
            self.assertTrue(os.path.exists(result_path2))
    
    def test_save_chart_special_characters(self):
        """Test save_chart with song titles containing special characters."""
        image = self.renderer.create_image()
        title = 'Song "With" Special: Characters?'
        
        with tempfile.TemporaryDirectory() as temp_dir:
            result_path = self.renderer.save_chart(image, title, temp_dir)
            expected_path = os.path.join(temp_dir, "Song_With_Special_Characters.png")
            
            self.assertEqual(result_path, expected_path)
            self.assertTrue(os.path.exists(result_path))
    
    def test_filename_generation_edge_cases(self):
        """Test filename generation with various edge cases."""
        test_cases = [
            ("Normal Song", "Normal_Song.png"),
            ("Song.with.dots", "Song.with.dots.png"),
            ("Song-with-dashes", "Song-with-dashes.png"),
            ("Song_with_underscores", "Song_with_underscores.png"),
            ("123 Numeric Song", "123_Numeric_Song.png"),
            ("Ñoño Español", "Ñoño_Español.png"),  # Unicode characters
            ("   Leading and trailing spaces   ", "Leading_and_trailing_spaces.png"),
            ('Song "With" Special: Characters?', "Song_With_Special_Characters.png"),
        ]
        
        for title, expected in test_cases:
            with tempfile.TemporaryDirectory() as temp_dir:
                result = self.renderer.generate_filename(title, temp_dir)
                expected_path = os.path.join(temp_dir, expected)
                self.assertEqual(result, expected_path, f"Failed for title: '{title}'")
    
    def test_save_image_return_value(self):
        """Test that save_image returns the correct filepath."""
        image = self.renderer.create_image()
        
        # Test with explicit filepath
        with tempfile.NamedTemporaryFile(suffix='.png', delete=False) as tmp_file:
            tmp_path = tmp_file.name
        
        try:
            result = self.renderer.save_image(image, filepath=tmp_path)
            self.assertEqual(result, tmp_path)
        finally:
            if os.path.exists(tmp_path):
                os.unlink(tmp_path)
        
        # Test with song title
        with tempfile.TemporaryDirectory() as temp_dir:
            result = self.renderer.save_image(image, song_title="Test", output_dir=temp_dir)
            expected = os.path.join(temp_dir, "Test.png")
            self.assertEqual(result, expected)
    
    def test_get_diagram_dimensions(self):
        """Test getting diagram dimensions."""
        width, height = self.renderer.get_diagram_dimensions()
        
        # Should be based on circle radius and spacing
        expected_spacing = self.renderer.circle_radius // 2  # 5
        expected_width = self.renderer.circle_radius * 4 + expected_spacing  # 40 + 5 = 45
        expected_height = self.renderer.circle_radius * 4 + expected_spacing  # 40 + 5 = 45
        
        self.assertEqual(width, expected_width)
        self.assertEqual(height, expected_height)
    
    def test_get_note_label_height(self):
        """Test getting note label height."""
        height = self.renderer.get_note_label_height()
        
        # Should return a positive integer
        self.assertIsInstance(height, int)
        self.assertGreater(height, 0)
        
        # Should be reasonable for text height (not too small or too large)
        self.assertGreater(height, 10)  # At least 10 pixels
        self.assertLess(height, 100)    # Less than 100 pixels
    
    def test_render_note_row_single_note(self):
        """Test rendering a row with a single note."""
        image = self.renderer.create_image()
        notes = ["A"]
        fingering_patterns = {"A": [True, False, True, False]}
        y_position = 100
        
        # Should not raise any exceptions
        self.renderer.render_note_row(image, notes, fingering_patterns, y_position)
        self.assertIsInstance(image, Image.Image)
    
    def test_render_note_row_multiple_notes(self):
        """Test rendering a row with multiple notes."""
        image = self.renderer.create_image()
        notes = ["F", "G", "A"]
        fingering_patterns = {
            "F": [True, True, True, True],
            "G": [True, False, True, True],
            "A": [True, False, True, False]
        }
        y_position = 100
        
        # Should not raise any exceptions
        self.renderer.render_note_row(image, notes, fingering_patterns, y_position)
        self.assertIsInstance(image, Image.Image)
    
    def test_render_note_row_empty_list(self):
        """Test rendering a row with no notes."""
        image = self.renderer.create_image()
        notes = []
        fingering_patterns = {}
        y_position = 100
        
        # Should not raise any exceptions and should return early
        self.renderer.render_note_row(image, notes, fingering_patterns, y_position)
        self.assertIsInstance(image, Image.Image)
    
    def test_render_note_row_missing_pattern(self):
        """Test that missing fingering pattern raises appropriate error."""
        image = self.renderer.create_image()
        notes = ["A", "B"]  # B is not in patterns
        fingering_patterns = {"A": [True, False, True, False]}
        y_position = 100
        
        with self.assertRaises(ValueError) as context:
            self.renderer.render_note_row(image, notes, fingering_patterns, y_position)
        
        self.assertIn("No fingering pattern found for note 'B'", str(context.exception))
    
    def test_render_note_row_positioning(self):
        """Test that notes in a row are positioned correctly."""
        image = self.renderer.create_image()
        notes = ["F", "G"]
        fingering_patterns = {
            "F": [True, True, True, True],
            "G": [True, False, True, True]
        }
        y_position = 100
        
        # Get image state before drawing
        pixels_before = list(image.getdata())
        
        self.renderer.render_note_row(image, notes, fingering_patterns, y_position)
        
        # Get image state after drawing
        pixels_after = list(image.getdata())
        
        # Should have changed some pixels (notes were drawn)
        self.assertNotEqual(pixels_before, pixels_after)
    
    def test_render_note_row_centering(self):
        """Test that note rows are centered in the image."""
        image = self.renderer.create_image()
        notes = ["A"]
        fingering_patterns = {"A": [True, False, True, False]}
        y_position = 100
        
        # For a single note, it should be centered
        # We can't easily test the exact positioning without complex pixel analysis,
        # but we can verify the method completes successfully
        self.renderer.render_note_row(image, notes, fingering_patterns, y_position)
        self.assertIsInstance(image, Image.Image)
    
    def test_render_note_row_all_supported_notes(self):
        """Test rendering a row with all supported notes."""
        image = self.renderer.create_image()
        notes = ["F", "G", "A", "Bb", "C", "D", "E"]
        fingering_patterns = {
            "F": [True, True, True, True],
            "G": [True, False, True, True],
            "A": [True, False, True, False],
            "Bb": [True, False, False, False],
            "C": [False, False, True, True],
            "D": [False, False, True, False],
            "E": [False, True, False, False]
        }
        y_position = 50
        
        # Should not raise any exceptions
        self.renderer.render_note_row(image, notes, fingering_patterns, y_position)
        self.assertIsInstance(image, Image.Image)
    
    def test_integration_full_diagram_with_label(self):
        """Integration test: render complete diagram with note label."""
        image = self.renderer.create_image()
        
        # Render a complete fingering diagram with label
        pattern = [True, False, True, False]  # Note A pattern
        diagram_position = (100, 100)
        
        # Render the diagram
        self.renderer.render_fingering_diagram(image, pattern, diagram_position)
        
        # Calculate label position (below the diagram)
        diagram_width, diagram_height = self.renderer.get_diagram_dimensions()
        label_height = self.renderer.get_note_label_height()
        label_position = (
            diagram_position[0] + diagram_width // 2,
            diagram_position[1] + diagram_height + label_height // 2
        )
        
        # Render the label
        self.renderer.render_note_label(image, "A", label_position)
        
        # Should complete without errors
        self.assertIsInstance(image, Image.Image)
    
    def test_integration_title_and_note_row(self):
        """Integration test: render title and note row together."""
        image = self.renderer.create_image()
        
        # Render title
        title = "Test Song"
        title_position = self.layout_info.title_position
        self.renderer.render_title(image, title, title_position)
        
        # Render note row
        notes = ["F", "G", "A"]
        fingering_patterns = {
            "F": [True, True, True, True],
            "G": [True, False, True, True],
            "A": [True, False, True, False]
        }
        y_position = 100
        self.renderer.render_note_row(image, notes, fingering_patterns, y_position)
        
        # Should complete without errors
        self.assertIsInstance(image, Image.Image)


if __name__ == '__main__':
    unittest.main()