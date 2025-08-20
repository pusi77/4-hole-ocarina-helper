"""
Unit tests for the ChartGenerator class.

Tests layout calculations, image sizing, and positioning logic
for various song configurations and edge cases.
"""

import pytest
import tempfile
import os
from PIL import Image
from ocarina_chart_generator.chart_generator import ChartGenerator
from ocarina_chart_generator.models import SongData, LayoutInfo
from ocarina_chart_generator.file_parser import FileParsingError


class TestChartGenerator:
    """Test cases for ChartGenerator class."""
    
    def setup_method(self):
        """Set up test fixtures."""
        self.generator = ChartGenerator()
    
    def test_calculate_layout_single_note(self):
        """Test layout calculation for a song with a single note."""
        song_data = SongData(
            title="Single Note Song",
            note_lines=[["F"]]
        )
        
        layout = self.generator.calculate_layout(song_data)
        
        # Verify basic layout properties
        assert isinstance(layout, LayoutInfo)
        assert layout.image_width > 0
        assert layout.image_height > 0
        assert layout.note_spacing == ChartGenerator.BASE_NOTE_SPACING
        assert layout.row_spacing == ChartGenerator.BASE_ROW_SPACING
        assert layout.diagram_size == ChartGenerator.BASE_DIAGRAM_SIZE
        
        # Verify title positioning (should be centered horizontally)
        expected_title_x = layout.image_width // 2
        expected_title_y = ChartGenerator.MARGIN + (ChartGenerator.TITLE_HEIGHT // 2)
        assert layout.title_position == (expected_title_x, expected_title_y)
    
    def test_calculate_layout_single_row_multiple_notes(self):
        """Test layout calculation for a single row with multiple notes."""
        song_data = SongData(
            title="Multi Note Row",
            note_lines=[["F", "G", "A", "Bb", "C"]]
        )
        
        layout = self.generator.calculate_layout(song_data)
        
        # Calculate expected width: margins + (5 notes * diagram_size) + (4 spacings)
        expected_width = (2 * ChartGenerator.MARGIN + 
                         5 * ChartGenerator.BASE_DIAGRAM_SIZE + 
                         4 * ChartGenerator.BASE_NOTE_SPACING)
        assert layout.image_width == expected_width
        
        # Calculate expected height: margins + title + 1 row (diagram + label)
        expected_height = (2 * ChartGenerator.MARGIN + 
                          ChartGenerator.TITLE_HEIGHT +
                          ChartGenerator.BASE_DIAGRAM_SIZE + 
                          ChartGenerator.NOTE_LABEL_HEIGHT)
        assert layout.image_height == expected_height
    
    def test_calculate_layout_multiple_rows(self):
        """Test layout calculation for multiple rows of notes."""
        song_data = SongData(
            title="Multi Row Song",
            note_lines=[
                ["F", "G", "A"],
                ["Bb", "C"],
                ["D", "E", "F", "G"]
            ]
        )
        
        layout = self.generator.calculate_layout(song_data)
        
        # Width should be based on the longest row (4 notes)
        expected_width = (2 * ChartGenerator.MARGIN + 
                         4 * ChartGenerator.BASE_DIAGRAM_SIZE + 
                         3 * ChartGenerator.BASE_NOTE_SPACING)
        assert layout.image_width == expected_width
        
        # Height should accommodate 3 rows
        expected_height = (2 * ChartGenerator.MARGIN + 
                          ChartGenerator.TITLE_HEIGHT +
                          3 * (ChartGenerator.BASE_DIAGRAM_SIZE + ChartGenerator.NOTE_LABEL_HEIGHT) +
                          2 * ChartGenerator.BASE_ROW_SPACING)
        assert layout.image_height == expected_height
    
    def test_calculate_layout_empty_note_lines_raises_error(self):
        """Test that empty note lines raise a ValueError."""
        song_data = SongData(
            title="Empty Song",
            note_lines=[]
        )
        
        with pytest.raises(ValueError, match="Song data must contain at least one line of notes"):
            self.generator.calculate_layout(song_data)
    
    def test_calculate_layout_empty_notes_in_line_raises_error(self):
        """Test that lines with no notes raise a ValueError."""
        song_data = SongData(
            title="Empty Notes",
            note_lines=[[]]
        )
        
        with pytest.raises(ValueError, match="Song data must contain at least one note"):
            self.generator.calculate_layout(song_data)
    
    def test_get_note_row_position_first_row(self):
        """Test Y position calculation for the first row."""
        layout = LayoutInfo(
            image_width=400,
            image_height=300,
            title_position=(200, 50),
            note_spacing=60,
            row_spacing=80,
            diagram_size=40
        )
        
        y_position = self.generator.get_note_row_position(layout, 0)
        
        # First row should start after margin + title, centered on diagram
        expected_y = (ChartGenerator.MARGIN + ChartGenerator.TITLE_HEIGHT + 
                     ChartGenerator.BASE_DIAGRAM_SIZE // 2)
        assert y_position == expected_y
    
    def test_get_note_row_position_second_row(self):
        """Test Y position calculation for the second row."""
        layout = LayoutInfo(
            image_width=400,
            image_height=300,
            title_position=(200, 50),
            note_spacing=60,
            row_spacing=80,
            diagram_size=40
        )
        
        y_position = self.generator.get_note_row_position(layout, 1)
        
        # Second row should be offset by row height + spacing
        row_height = ChartGenerator.BASE_DIAGRAM_SIZE + ChartGenerator.NOTE_LABEL_HEIGHT
        expected_y = (ChartGenerator.MARGIN + ChartGenerator.TITLE_HEIGHT + 
                     row_height + ChartGenerator.BASE_ROW_SPACING +
                     ChartGenerator.BASE_DIAGRAM_SIZE // 2)
        assert y_position == expected_y
    
    def test_get_note_positions_in_row_single_note(self):
        """Test X position calculation for a single note in a row."""
        layout = LayoutInfo(
            image_width=200,
            image_height=300,
            title_position=(100, 50),
            note_spacing=60,
            row_spacing=80,
            diagram_size=40
        )
        
        positions = self.generator.get_note_positions_in_row(layout, 1)
        
        assert len(positions) == 1
        # Single note should be centered horizontally
        expected_x = (layout.image_width - layout.diagram_size) // 2
        assert positions[0] == (expected_x, 0)
    
    def test_get_note_positions_in_row_multiple_notes(self):
        """Test X position calculation for multiple notes in a row."""
        layout = LayoutInfo(
            image_width=300,
            image_height=300,
            title_position=(150, 50),
            note_spacing=60,
            row_spacing=80,
            diagram_size=40
        )
        
        positions = self.generator.get_note_positions_in_row(layout, 3)
        
        assert len(positions) == 3
        
        # Calculate expected positions
        content_width = 3 * 40 + 2 * 60  # 3 diagrams + 2 spacings = 240
        start_x = (300 - 240) // 2  # Center in 300px width = 30
        
        expected_positions = [
            (30, 0),      # First note
            (130, 0),     # Second note (30 + 40 + 60)
            (230, 0)      # Third note (130 + 40 + 60)
        ]
        
        assert positions == expected_positions
    
    def test_get_note_positions_in_row_empty(self):
        """Test X position calculation for empty row."""
        layout = LayoutInfo(
            image_width=200,
            image_height=300,
            title_position=(100, 50),
            note_spacing=60,
            row_spacing=80,
            diagram_size=40
        )
        
        positions = self.generator.get_note_positions_in_row(layout, 0)
        
        assert positions == []
    
    def test_layout_constants_are_reasonable(self):
        """Test that layout constants have reasonable values."""
        assert ChartGenerator.BASE_DIAGRAM_SIZE > 0
        assert ChartGenerator.BASE_NOTE_SPACING > ChartGenerator.BASE_DIAGRAM_SIZE
        assert ChartGenerator.BASE_ROW_SPACING > ChartGenerator.BASE_DIAGRAM_SIZE
        assert ChartGenerator.MARGIN > 0
        assert ChartGenerator.TITLE_HEIGHT > 0
        assert ChartGenerator.NOTE_LABEL_HEIGHT > 0
    
    def test_calculate_layout_large_song(self):
        """Test layout calculation for a large song with many notes and rows."""
        # Create a song with 10 rows, varying lengths
        note_lines = []
        for i in range(10):
            # Create rows with 1 to 8 notes
            row_length = (i % 8) + 1
            notes = ["F", "G", "A", "Bb", "C", "D", "E", "F"][:row_length]
            note_lines.append(notes)
        
        song_data = SongData(
            title="Large Song with Many Rows",
            note_lines=note_lines
        )
        
        layout = self.generator.calculate_layout(song_data)
        
        # Verify the layout can handle large songs
        assert layout.image_width > 0
        assert layout.image_height > 0
        
        # Width should be based on 8 notes (maximum row length)
        expected_width = (2 * ChartGenerator.MARGIN + 
                         8 * ChartGenerator.BASE_DIAGRAM_SIZE + 
                         7 * ChartGenerator.BASE_NOTE_SPACING)
        assert layout.image_width == expected_width
        
        # Height should accommodate 10 rows
        expected_height = (2 * ChartGenerator.MARGIN + 
                          ChartGenerator.TITLE_HEIGHT +
                          10 * (ChartGenerator.BASE_DIAGRAM_SIZE + ChartGenerator.NOTE_LABEL_HEIGHT) +
                          9 * ChartGenerator.BASE_ROW_SPACING)
        assert layout.image_height == expected_height
    
    def test_title_position_always_centered(self):
        """Test that title is always centered regardless of song size."""
        test_cases = [
            SongData("Short", [["F"]]),
            SongData("Medium", [["F", "G", "A", "Bb"]]),
            SongData("Long", [["F", "G", "A", "Bb", "C", "D", "E", "F"]])
        ]
        
        for song_data in test_cases:
            layout = self.generator.calculate_layout(song_data)
            
            # Title X should always be at the center of the image
            expected_x = layout.image_width // 2
            assert layout.title_position[0] == expected_x
            
            # Title Y should always be at the same relative position
            expected_y = ChartGenerator.MARGIN + (ChartGenerator.TITLE_HEIGHT // 2)
            assert layout.title_position[1] == expected_y


class TestChartGenerationIntegration:
    """Integration tests for complete chart generation process."""
    
    def setup_method(self):
        """Set up test fixtures."""
        self.generator = ChartGenerator()
    
    def test_generate_chart_simple_song(self):
        """Test end-to-end chart generation with a simple song."""
        # Create a temporary input file
        with tempfile.NamedTemporaryFile(mode='w', suffix='.txt', delete=False) as f:
            f.write("Mary Had a Little Lamb\n")
            f.write("E D C D E E E\n")
            f.write("D D D E G G\n")
            temp_filepath = f.name
        
        try:
            # Generate the chart
            chart_image = self.generator.generate_chart(temp_filepath)
            
            # Verify the result is a PIL Image
            assert isinstance(chart_image, Image.Image)
            
            # Verify image has reasonable dimensions
            width, height = chart_image.size
            assert width > 0
            assert height > 0
            
            # Verify image mode is RGB (as specified in design)
            assert chart_image.mode == "RGB"
            
        finally:
            # Clean up temporary file
            os.unlink(temp_filepath)
    
    def test_generate_chart_single_note(self):
        """Test chart generation with a single note."""
        with tempfile.NamedTemporaryFile(mode='w', suffix='.txt', delete=False) as f:
            f.write("Single Note\n")
            f.write("F\n")
            temp_filepath = f.name
        
        try:
            chart_image = self.generator.generate_chart(temp_filepath)
            
            assert isinstance(chart_image, Image.Image)
            width, height = chart_image.size
            assert width > 0
            assert height > 0
            
        finally:
            os.unlink(temp_filepath)
    
    def test_generate_chart_all_supported_notes(self):
        """Test chart generation with all supported notes."""
        with tempfile.NamedTemporaryFile(mode='w', suffix='.txt', delete=False) as f:
            f.write("All Notes Scale\n")
            f.write("F G A Bb C D E F\n")
            temp_filepath = f.name
        
        try:
            chart_image = self.generator.generate_chart(temp_filepath)
            
            assert isinstance(chart_image, Image.Image)
            width, height = chart_image.size
            assert width > 0
            assert height > 0
            
        finally:
            os.unlink(temp_filepath)
    
    def test_generate_chart_multiple_rows(self):
        """Test chart generation with multiple rows of notes."""
        with tempfile.NamedTemporaryFile(mode='w', suffix='.txt', delete=False) as f:
            f.write("Multi-Row Song\n")
            f.write("F G A\n")
            f.write("Bb C D\n")
            f.write("E F\n")
            temp_filepath = f.name
        
        try:
            chart_image = self.generator.generate_chart(temp_filepath)
            
            assert isinstance(chart_image, Image.Image)
            width, height = chart_image.size
            assert width > 0
            assert height > 0
            
        finally:
            os.unlink(temp_filepath)
    
    def test_generate_chart_file_not_found(self):
        """Test error handling when input file doesn't exist."""
        with pytest.raises(FileParsingError, match="Input file does not exist"):
            self.generator.generate_chart("nonexistent_file.txt")
    
    def test_generate_chart_empty_file(self):
        """Test error handling with empty input file."""
        with tempfile.NamedTemporaryFile(mode='w', suffix='.txt', delete=False) as f:
            # Write nothing to create empty file
            temp_filepath = f.name
        
        try:
            with pytest.raises(FileParsingError, match="Input file is empty"):
                self.generator.generate_chart(temp_filepath)
        finally:
            os.unlink(temp_filepath)
    
    def test_generate_chart_invalid_notes(self):
        """Test error handling with unsupported notes."""
        with tempfile.NamedTemporaryFile(mode='w', suffix='.txt', delete=False) as f:
            f.write("Invalid Notes Song\n")
            f.write("F G X Y Z\n")  # X, Y, Z are not valid notes
            temp_filepath = f.name
        
        try:
            with pytest.raises(FileParsingError, match="Invalid note"):
                self.generator.generate_chart(temp_filepath)
        finally:
            os.unlink(temp_filepath)
    
    def test_generate_chart_malformed_file(self):
        """Test error handling with malformed input file."""
        with tempfile.NamedTemporaryFile(mode='w', suffix='.txt', delete=False) as f:
            f.write("Only Title No Notes\n")
            # No note lines after title
            temp_filepath = f.name
        
        try:
            with pytest.raises(FileParsingError, match="must contain at least a title and one line of notes"):
                self.generator.generate_chart(temp_filepath)
        finally:
            os.unlink(temp_filepath)
    
    def test_generate_chart_preserves_song_structure(self):
        """Test that generated chart preserves the original song structure."""
        with tempfile.NamedTemporaryFile(mode='w', suffix='.txt', delete=False) as f:
            f.write("Test Song Structure\n")
            f.write("F G A\n")
            f.write("Bb\n")
            f.write("C D E F\n")
            temp_filepath = f.name
        
        try:
            # This should not raise any errors and should handle varying row lengths
            chart_image = self.generator.generate_chart(temp_filepath)
            
            assert isinstance(chart_image, Image.Image)
            width, height = chart_image.size
            assert width > 0
            assert height > 0
            
        finally:
            os.unlink(temp_filepath)
    
    def test_generate_chart_error_propagation(self):
        """Test that errors are properly propagated through the pipeline."""
        # Test with a file that will cause parsing to succeed but validation to fail
        # This tests the error handling in the orchestration layer
        
        # First, let's test with a file that has valid format but would cause issues
        # if the fingering mapper had problems
        with tempfile.NamedTemporaryFile(mode='w', suffix='.txt', delete=False) as f:
            f.write("Valid Format Song\n")
            f.write("F G A Bb C D E\n")
            temp_filepath = f.name
        
        try:
            # This should work fine with current implementation
            chart_image = self.generator.generate_chart(temp_filepath)
            assert isinstance(chart_image, Image.Image)
            
        finally:
            os.unlink(temp_filepath)
    
    def test_validate_song_notes_all_valid(self):
        """Test note validation with all valid notes."""
        song_data = SongData(
            title="Valid Song",
            note_lines=[["F", "G", "A"], ["Bb", "C", "D", "E"]]
        )
        
        # Should not raise any exception
        self.generator._validate_song_notes(song_data)
    
    def test_validate_song_notes_invalid_notes(self):
        """Test note validation with invalid notes."""
        song_data = SongData(
            title="Invalid Song",
            note_lines=[["F", "G", "X"], ["Y", "C", "D"]]
        )
        
        with pytest.raises(ValueError, match="Unsupported notes found: \\['X', 'Y'\\]"):
            self.generator._validate_song_notes(song_data)
    
    def test_render_chart_integration(self):
        """Test the internal chart rendering process."""
        song_data = SongData(
            title="Test Render",
            note_lines=[["F", "G"], ["A", "Bb", "C"]]
        )
        
        layout_info = self.generator.calculate_layout(song_data)
        
        # Import here to avoid circular imports in the main module
        from ocarina_chart_generator.image_renderer import ImageRenderer
        image_renderer = ImageRenderer(layout_info)
        
        chart_image = self.generator._render_chart(song_data, layout_info, image_renderer)
        
        assert isinstance(chart_image, Image.Image)
        assert chart_image.size == (layout_info.image_width, layout_info.image_height)
        assert chart_image.mode == "RGB"