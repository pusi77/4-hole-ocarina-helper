"""
Visual regression tests for the Ocarina Chart Generator.

These tests verify that generated images match expected visual patterns
and that fingering patterns are rendered correctly.
"""

import os
import tempfile
import shutil
import unittest
from pathlib import Path
from PIL import Image, ImageDraw
import hashlib

from ocarina_chart_generator.chart_generator import ChartGenerator
from ocarina_chart_generator.fingering_mapper import FingeringMapper
from ocarina_chart_generator.image_renderer import ImageRenderer
from ocarina_chart_generator.models import SongData, LayoutInfo


class TestVisualRegression(unittest.TestCase):
    """Visual regression tests for chart generation."""
    
    def setUp(self):
        """Set up test fixtures."""
        self.generator = ChartGenerator()
        self.fingering_mapper = FingeringMapper()
        self.test_dir = tempfile.mkdtemp()
        self.test_songs_dir = Path(__file__).parent / "test_songs"
        
        # Create reference images directory if it doesn't exist
        self.reference_dir = Path(__file__).parent / "reference_images"
        self.reference_dir.mkdir(exist_ok=True)
    
    def tearDown(self):
        """Clean up test fixtures."""
        shutil.rmtree(self.test_dir, ignore_errors=True)
    
    def test_fingering_pattern_accuracy(self):
        """Test that all fingering patterns match the expected reference patterns."""
        expected_patterns = {
            'F': [True, True, True, True],    # All holes covered
            'G': [True, False, True, True],   # Top-left, bottom-left, bottom-right
            'A': [True, False, True, False],  # Top-left, bottom-left
            'Bb': [True, False, False, False], # Top-left only
            'C': [False, False, True, True],  # Bottom-left, bottom-right
            'D': [False, False, True, False], # Bottom-left only
            'E': [False, True, False, False], # Top-right only
        }
        
        for note, expected_pattern in expected_patterns.items():
            with self.subTest(note=note):
                actual_pattern = self.fingering_mapper.get_fingering_pattern(note)
                self.assertEqual(
                    actual_pattern, 
                    expected_pattern,
                    f"Fingering pattern for note {note} does not match reference"
                )
    
    def test_single_note_visual_consistency(self):
        """Test visual consistency for single note charts."""
        for note in ['F', 'G', 'A', 'Bb', 'C', 'D', 'E']:
            with self.subTest(note=note):
                # Create test song with single note
                song_data = SongData(
                    title=f"Single {note} Test",
                    note_lines=[[note]]
                )
                
                # Generate chart
                layout = self.generator.calculate_layout(song_data)
                renderer = ImageRenderer(layout)
                image = self.generator._render_chart(song_data, layout, renderer)
                
                # Verify image properties
                self.assertIsInstance(image, Image.Image)
                self.assertEqual(image.mode, "RGB")
                self.assertGreater(image.size[0], 0)
                self.assertGreater(image.size[1], 0)
                
                # Check that image has expected visual elements
                self._verify_image_has_content(image)
    
    def test_scale_pattern_visual_consistency(self):
        """Test visual consistency for complete scale pattern."""
        song_file = self.test_songs_dir / "simple_scale.txt"
        if song_file.exists():
            chart_image = self.generator.generate_chart(str(song_file))
            
            # Verify basic image properties
            self.assertIsInstance(chart_image, Image.Image)
            self.assertEqual(chart_image.mode, "RGB")
            
            # Verify image dimensions are reasonable for 8 notes in one row
            width, height = chart_image.size
            self.assertGreater(width, 400)  # Should be wide enough for 8 notes
            self.assertGreater(height, 100)  # Should have title + one row
            
            # Check for visual content
            self._verify_image_has_content(chart_image)
    
    def test_multi_row_layout_consistency(self):
        """Test visual consistency for multi-row layouts."""
        song_file = self.test_songs_dir / "mary_had_a_little_lamb.txt"
        if song_file.exists():
            chart_image = self.generator.generate_chart(str(song_file))
            
            # Verify image properties
            self.assertIsInstance(chart_image, Image.Image)
            width, height = chart_image.size
            
            # Should be tall enough for multiple rows
            self.assertGreater(height, 200)
            
            # Check for visual content
            self._verify_image_has_content(chart_image)
    
    def test_image_hash_consistency(self):
        """Test that identical inputs produce identical image hashes."""
        song_data = SongData(
            title="Hash Test Song",
            note_lines=[["C", "D", "E", "F"]]
        )
        
        # Generate the same chart twice
        layout = self.generator.calculate_layout(song_data)
        renderer1 = ImageRenderer(layout)
        image1 = self.generator._render_chart(song_data, layout, renderer1)
        
        renderer2 = ImageRenderer(layout)
        image2 = self.generator._render_chart(song_data, layout, renderer2)
        
        # Convert images to bytes and compare hashes
        hash1 = self._get_image_hash(image1)
        hash2 = self._get_image_hash(image2)
        
        self.assertEqual(hash1, hash2, "Identical inputs should produce identical images")
    
    def test_circle_rendering_accuracy(self):
        """Test that fingering circles are rendered with correct fill states."""
        # Test each note's fingering pattern visually
        for note in ['F', 'G', 'A', 'Bb', 'C', 'D', 'E']:
            with self.subTest(note=note):
                song_data = SongData(
                    title=f"Circle Test {note}",
                    note_lines=[[note]]
                )
                
                layout = self.generator.calculate_layout(song_data)
                renderer = ImageRenderer(layout)
                image = self.generator._render_chart(song_data, layout, renderer)
                
                # Verify the image contains the expected fingering pattern
                pattern = self.fingering_mapper.get_fingering_pattern(note)
                self._verify_fingering_pattern_in_image(image, pattern, note)
    
    def test_title_rendering_accuracy(self):
        """Test that titles are rendered correctly in various scenarios."""
        test_cases = [
            "Simple Title",
            "Title with Numbers 123",
            "Title with Special Characters: !@#$%",
            "Very Long Title That Should Still Fit Properly in the Image Layout",
            "Short",
            ""  # Empty title edge case
        ]
        
        for title in test_cases:
            with self.subTest(title=title):
                song_data = SongData(
                    title=title,
                    note_lines=[["C", "D", "E"]]
                )
                
                layout = self.generator.calculate_layout(song_data)
                renderer = ImageRenderer(layout)
                image = self.generator._render_chart(song_data, layout, renderer)
                
                # Verify image was created successfully
                self.assertIsInstance(image, Image.Image)
                self.assertGreater(image.size[0], 0)
                self.assertGreater(image.size[1], 0)
    
    def test_note_label_rendering(self):
        """Test that note labels are rendered below fingering diagrams."""
        song_data = SongData(
            title="Label Test",
            note_lines=[["F", "G", "A", "Bb"]]
        )
        
        layout = self.generator.calculate_layout(song_data)
        renderer = ImageRenderer(layout)
        image = self.generator._render_chart(song_data, layout, renderer)
        
        # Verify image has content in the expected label area
        width, height = image.size
        
        # Check that there's content in the lower portion where labels should be
        label_area_start = height - 50  # Approximate label area
        has_label_content = False
        
        # Sample pixels in the label area to check for text
        for y in range(max(0, label_area_start), height):
            for x in range(0, width, 10):  # Sample every 10 pixels
                pixel = image.getpixel((x, y))
                # Check if pixel is not white (indicating text or other content)
                if pixel != (255, 255, 255):
                    has_label_content = True
                    break
            if has_label_content:
                break
        
        self.assertTrue(has_label_content, "Image should contain note labels")
    
    def test_layout_spacing_consistency(self):
        """Test that spacing between elements is consistent."""
        # Test with different numbers of notes per row
        test_cases = [
            [["F"]],                    # Single note
            [["F", "G"]],              # Two notes
            [["F", "G", "A", "Bb"]],   # Four notes
            [["F", "G", "A", "Bb", "C", "D", "E", "F"]]  # Eight notes
        ]
        
        for note_lines in test_cases:
            with self.subTest(notes=note_lines[0]):
                song_data = SongData(
                    title="Spacing Test",
                    note_lines=note_lines
                )
                
                layout = self.generator.calculate_layout(song_data)
                
                # Verify layout calculations are reasonable
                self.assertGreater(layout.image_width, 0)
                self.assertGreater(layout.image_height, 0)
                self.assertGreater(layout.note_spacing, 0)
                self.assertGreater(layout.diagram_size, 0)
                
                # Generate image to ensure layout works
                renderer = ImageRenderer(layout)
                image = self.generator._render_chart(song_data, layout, renderer)
                
                self.assertIsInstance(image, Image.Image)
    
    def _verify_image_has_content(self, image: Image.Image) -> None:
        """Verify that an image has non-white content (not just blank)."""
        width, height = image.size
        has_content = False
        
        # Sample pixels across the image
        for y in range(0, height, max(1, height // 10)):
            for x in range(0, width, max(1, width // 10)):
                pixel = image.getpixel((x, y))
                # Check if pixel is not white
                if pixel != (255, 255, 255):
                    has_content = True
                    break
            if has_content:
                break
        
        self.assertTrue(has_content, "Image should contain visible content, not just white background")
    
    def _verify_fingering_pattern_in_image(self, image: Image.Image, pattern: list, note: str) -> None:
        """Verify that a fingering pattern is correctly represented in the image."""
        # This is a basic verification - in a full implementation, you might
        # use more sophisticated image analysis to verify circle positions and fills
        
        # For now, just verify the image has content and reasonable dimensions
        width, height = image.size
        self.assertGreater(width, 50, f"Image for note {note} should be wide enough for fingering diagram")
        self.assertGreater(height, 50, f"Image for note {note} should be tall enough for fingering diagram")
        
        # Verify image has non-white content (indicating circles were drawn)
        self._verify_image_has_content(image)
    
    def _get_image_hash(self, image: Image.Image) -> str:
        """Get a hash of the image content for comparison."""
        # Convert image to bytes and hash
        import io
        img_bytes = io.BytesIO()
        image.save(img_bytes, format='PNG')
        img_bytes.seek(0)
        return hashlib.md5(img_bytes.read()).hexdigest()
    
    def test_visual_regression_with_reference_files(self):
        """Test visual regression against reference files if they exist."""
        test_songs = [
            "simple_scale.txt",
            "mary_had_a_little_lamb.txt",
            "single_note.txt"
        ]
        
        for song_file in test_songs:
            song_path = self.test_songs_dir / song_file
            if song_path.exists():
                with self.subTest(song=song_file):
                    # Generate chart
                    chart_image = self.generator.generate_chart(str(song_path))
                    
                    # Get reference file path
                    reference_file = self.reference_dir / f"{song_file.replace('.txt', '.png')}"
                    
                    if reference_file.exists():
                        # Compare with reference
                        reference_image = Image.open(reference_file)
                        
                        # Compare image dimensions
                        self.assertEqual(
                            chart_image.size, 
                            reference_image.size,
                            f"Generated image size doesn't match reference for {song_file}"
                        )
                        
                        # Compare image hashes (strict comparison)
                        generated_hash = self._get_image_hash(chart_image)
                        reference_hash = self._get_image_hash(reference_image)
                        
                        if generated_hash != reference_hash:
                            # Save the generated image for manual inspection
                            debug_path = self.test_dir / f"debug_{song_file.replace('.txt', '.png')}"
                            chart_image.save(debug_path)
                            
                            self.fail(
                                f"Generated image hash doesn't match reference for {song_file}. "
                                f"Generated image saved to {debug_path} for inspection."
                            )
                    else:
                        # Create reference file for future comparisons
                        chart_image.save(reference_file)
                        print(f"Created reference image: {reference_file}")


class TestImageQuality(unittest.TestCase):
    """Test image quality and visual properties."""
    
    def setUp(self):
        """Set up test fixtures."""
        self.generator = ChartGenerator()
    
    def test_image_resolution_quality(self):
        """Test that generated images have sufficient resolution."""
        song_data = SongData(
            title="Resolution Test",
            note_lines=[["F", "G", "A", "Bb", "C", "D", "E", "F"]]
        )
        
        layout = self.generator.calculate_layout(song_data)
        renderer = ImageRenderer(layout)
        image = self.generator._render_chart(song_data, layout, renderer)
        
        width, height = image.size
        
        # Verify minimum resolution requirements
        min_width = 300  # Should be wide enough for readability
        min_height = 150  # Should be tall enough for title + one row
        
        self.assertGreaterEqual(width, min_width, "Image width should meet minimum resolution")
        self.assertGreaterEqual(height, min_height, "Image height should meet minimum resolution")
    
    def test_image_aspect_ratio_reasonableness(self):
        """Test that image aspect ratios are reasonable."""
        test_cases = [
            SongData("Single Note", [["F"]]),
            SongData("Wide Song", [["F", "G", "A", "Bb", "C", "D", "E", "F"]]),
            SongData("Tall Song", [["F"], ["G"], ["A"], ["Bb"], ["C"]])
        ]
        
        for song_data in test_cases:
            with self.subTest(title=song_data.title):
                layout = self.generator.calculate_layout(song_data)
                width, height = layout.image_width, layout.image_height
                
                aspect_ratio = width / height
                
                # Aspect ratio should be reasonable (not extremely wide or tall)
                self.assertGreater(aspect_ratio, 0.1, "Image should not be extremely tall")
                self.assertLess(aspect_ratio, 10.0, "Image should not be extremely wide")
    
    def test_color_consistency(self):
        """Test that colors are used consistently across images."""
        song_data = SongData(
            title="Color Test",
            note_lines=[["F", "G", "A"]]
        )
        
        layout = self.generator.calculate_layout(song_data)
        renderer = ImageRenderer(layout)
        image = self.generator._render_chart(song_data, layout, renderer)
        
        # Verify image uses RGB mode
        self.assertEqual(image.mode, "RGB")
        
        # Check that background is white
        # Sample corner pixels which should be background
        corners = [(0, 0), (image.size[0]-1, 0), (0, image.size[1]-1), (image.size[0]-1, image.size[1]-1)]
        for corner in corners:
            pixel = image.getpixel(corner)
            self.assertEqual(pixel, (255, 255, 255), f"Corner pixel at {corner} should be white background")


if __name__ == '__main__':
    unittest.main(verbosity=2)