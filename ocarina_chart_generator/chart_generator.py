"""
Chart generation orchestration for the ocarina chart generator.

This module contains the ChartGenerator class that coordinates the overall
chart generation process, including layout calculations and component integration.
"""

from typing import Tuple
from PIL import Image
from .models import SongData, LayoutInfo
from .file_parser import FileParser, FileParsingError
from .fingering_mapper import FingeringMapper
from .image_renderer import ImageRenderer


class ChartGenerator:
    """
    Orchestrates the chart generation process.
    
    Handles layout calculations, image sizing, and coordinates between
    the file parser, fingering mapper, and image renderer components.
    """
    
    # Layout constants based on design specifications
    BASE_DIAGRAM_SIZE = 40  # Size of each fingering diagram in pixels
    BASE_NOTE_SPACING = 60  # Horizontal spacing between notes in pixels
    BASE_ROW_SPACING = 80   # Vertical spacing between rows in pixels
    TITLE_HEIGHT = 40       # Height reserved for title area
    MARGIN = 30             # Margin around the entire image
    TITLE_FONT_SIZE = 18    # Font size for title text
    NOTE_LABEL_HEIGHT = 20  # Height for note labels below diagrams
    
    def __init__(self):
        """Initialize the chart generator with required components."""
        self.file_parser = FileParser()
        self.fingering_mapper = FingeringMapper()
    
    def calculate_layout(self, song_data: SongData) -> LayoutInfo:
        """
        Calculate layout dimensions and positioning for the chart image.
        
        This method determines the optimal image size and positioning based on
        the song content, ensuring proper spacing and alignment for all elements.
        
        Args:
            song_data: The song data containing title and note sequences
            
        Returns:
            LayoutInfo object with calculated dimensions and positions
            
        Raises:
            ValueError: If song_data is invalid or contains no notes
        """
        if not song_data.note_lines:
            raise ValueError("Song data must contain at least one line of notes")
        
        # Calculate basic layout metrics
        max_notes_per_row = song_data.get_max_line_length()
        num_rows = len(song_data.note_lines)
        
        if max_notes_per_row == 0:
            raise ValueError("Song data must contain at least one note")
        
        # Calculate image dimensions
        image_width = self._calculate_image_width(max_notes_per_row)
        image_height = self._calculate_image_height(num_rows)
        
        # Calculate title position (centered horizontally, at top with margin)
        title_x = image_width // 2
        title_y = self.MARGIN + (self.TITLE_HEIGHT // 2)
        title_position = (title_x, title_y)
        
        return LayoutInfo(
            image_width=image_width,
            image_height=image_height,
            title_position=title_position,
            note_spacing=self.BASE_NOTE_SPACING,
            row_spacing=self.BASE_ROW_SPACING,
            diagram_size=self.BASE_DIAGRAM_SIZE
        )
    
    def _calculate_image_width(self, max_notes_per_row: int) -> int:
        """
        Calculate the required image width based on the maximum notes per row.
        
        Args:
            max_notes_per_row: Maximum number of notes in any single row
            
        Returns:
            Required image width in pixels
        """
        # Width = margins + (notes * diagram_size) + ((notes-1) * spacing)
        content_width = (max_notes_per_row * self.BASE_DIAGRAM_SIZE + 
                        (max_notes_per_row - 1) * self.BASE_NOTE_SPACING)
        return content_width + (2 * self.MARGIN)
    
    def _calculate_image_height(self, num_rows: int) -> int:
        """
        Calculate the required image height based on the number of note rows.
        
        Args:
            num_rows: Number of rows of notes
            
        Returns:
            Required image height in pixels
        """
        # Height = top margin + title area + (rows * diagram_size) + 
        #          (rows * label_height) + ((rows-1) * row_spacing) + bottom margin
        content_height = (self.TITLE_HEIGHT + 
                         num_rows * (self.BASE_DIAGRAM_SIZE + self.NOTE_LABEL_HEIGHT) +
                         (num_rows - 1) * self.BASE_ROW_SPACING)
        return content_height + (2 * self.MARGIN)
    
    def get_note_row_position(self, layout: LayoutInfo, row_index: int) -> int:
        """
        Calculate the Y position for a specific row of notes.
        
        Args:
            layout: The layout information for the chart
            row_index: Zero-based index of the row
            
        Returns:
            Y coordinate for the center of the fingering diagrams in this row
        """
        # Start after title area and margin
        start_y = self.MARGIN + self.TITLE_HEIGHT
        
        # Add spacing for previous rows
        row_height = self.BASE_DIAGRAM_SIZE + self.NOTE_LABEL_HEIGHT
        y_position = start_y + (row_index * (row_height + self.BASE_ROW_SPACING))
        
        # Return center position of the diagram area
        return y_position + (self.BASE_DIAGRAM_SIZE // 2)
    
    def generate_chart(self, input_filepath: str) -> Image.Image:
        """
        Generate a complete fingering chart from an input file.
        
        This method orchestrates the entire chart generation process:
        1. Parse the input file to extract song data
        2. Calculate layout dimensions
        3. Create and render the chart image
        4. Return the generated image
        
        Args:
            input_filepath: Path to the input text file containing song data
            
        Returns:
            PIL Image object containing the generated fingering chart
            
        Raises:
            FileParsingError: If the input file cannot be parsed
            ValueError: If the song data is invalid or contains unsupported notes
            RuntimeError: If chart generation fails due to processing errors
        """
        try:
            # Step 1: Parse the input file
            song_data = self.file_parser.parse_song_file(input_filepath)
            
            # Step 2: Validate song data integrity
            self._validate_song_data_integrity(song_data)
            
            # Step 3: Validate all notes are supported by the fingering mapper
            self._validate_song_notes(song_data)
            
            # Step 4: Calculate layout with error handling
            try:
                layout_info = self.calculate_layout(song_data)
            except (ValueError, OverflowError) as e:
                raise RuntimeError(
                    f"Failed to calculate chart layout: {str(e)}. "
                    "The song may be too large or contain invalid data."
                ) from e
            
            # Step 5: Create image renderer and generate chart
            try:
                image_renderer = ImageRenderer(layout_info)
                chart_image = self._render_chart(song_data, layout_info, image_renderer)
            except (OSError, IOError) as e:
                raise RuntimeError(
                    f"Failed to create or render chart image: {str(e)}. "
                    "This may be due to insufficient memory or system resources."
                ) from e
            except Exception as e:
                raise RuntimeError(
                    f"Image rendering failed: {str(e)}. "
                    "Please check that your system supports image processing."
                ) from e
            
            # Step 6: Validate the generated image
            self._validate_generated_image(chart_image)
            
            return chart_image
            
        except FileParsingError:
            # Re-raise file parsing errors as-is (they have good error messages)
            raise
        except ValueError as e:
            # Re-raise validation errors as-is
            raise
        except RuntimeError:
            # Re-raise runtime errors as-is (they have context)
            raise
        except MemoryError as e:
            raise RuntimeError(
                "Insufficient memory to generate chart. "
                "Try reducing the song size or closing other applications."
            ) from e
        except Exception as e:
            # Wrap unexpected errors in a RuntimeError with context
            raise RuntimeError(
                f"Chart generation failed due to an unexpected error: {str(e)}. "
                "Please check your input file and system configuration."
            ) from e
    
    def _validate_song_data_integrity(self, song_data: SongData) -> None:
        """
        Validate the integrity and reasonableness of song data.
        
        Args:
            song_data: The song data to validate
            
        Raises:
            ValueError: If song data is invalid or unreasonable
        """
        if not song_data:
            raise ValueError("Song data is None or empty")
        
        if not song_data.title:
            raise ValueError("Song title is empty or None")
        
        if not song_data.note_lines:
            raise ValueError("Song contains no note lines")
        
        # Check for reasonable limits to prevent resource exhaustion
        max_title_length = 1000
        if len(song_data.title) > max_title_length:
            raise ValueError(
                f"Song title is too long ({len(song_data.title)} characters). "
                f"Maximum allowed is {max_title_length} characters."
            )
        
        max_lines = 100
        if len(song_data.note_lines) > max_lines:
            raise ValueError(
                f"Song has too many lines ({len(song_data.note_lines)}). "
                f"Maximum allowed is {max_lines} lines."
            )
        
        max_notes_per_line = 50
        for line_num, line in enumerate(song_data.note_lines, 1):
            if len(line) > max_notes_per_line:
                raise ValueError(
                    f"Line {line_num} has too many notes ({len(line)}). "
                    f"Maximum allowed is {max_notes_per_line} notes per line."
                )
        
        total_notes = song_data.get_total_notes()
        max_total_notes = 1000
        if total_notes > max_total_notes:
            raise ValueError(
                f"Song has too many total notes ({total_notes}). "
                f"Maximum allowed is {max_total_notes} notes."
            )
    
    def _validate_song_notes(self, song_data: SongData) -> None:
        """
        Validate that all notes in the song are supported by the fingering mapper.
        
        Args:
            song_data: The song data to validate
            
        Raises:
            ValueError: If any notes are not supported
        """
        all_notes = []
        for line in song_data.note_lines:
            all_notes.extend(line)
        
        invalid_notes = self.fingering_mapper.validate_note_sequence(all_notes)
        if invalid_notes:
            # Remove duplicates and sort for better error message
            unique_invalid = sorted(set(invalid_notes))
            supported_notes = sorted(self.fingering_mapper.get_supported_notes())
            raise ValueError(
                f"Unsupported notes found: {unique_invalid}. "
                f"Supported notes are: {supported_notes}"
            )
    
    def _validate_generated_image(self, image: Image.Image) -> None:
        """
        Validate that the generated image is valid and reasonable.
        
        Args:
            image: The generated PIL Image to validate
            
        Raises:
            RuntimeError: If the image is invalid
        """
        if not image:
            raise RuntimeError("Generated image is None")
        
        if not isinstance(image, Image.Image):
            raise RuntimeError(f"Generated object is not a PIL Image, got {type(image)}")
        
        width, height = image.size
        if width <= 0 or height <= 0:
            raise RuntimeError(f"Generated image has invalid dimensions: {width}x{height}")
        
        # Check for reasonable size limits (prevent extremely large images)
        max_dimension = 10000  # 10k pixels should be more than enough
        if width > max_dimension or height > max_dimension:
            raise RuntimeError(
                f"Generated image is too large: {width}x{height}. "
                f"Maximum dimension is {max_dimension} pixels."
            )
        
        # Verify image mode
        if image.mode not in ['RGB', 'RGBA', 'L']:
            raise RuntimeError(f"Generated image has unsupported mode: {image.mode}")
        
        # Basic sanity check - image should have some content
        try:
            # Try to access a pixel to ensure the image data is valid
            image.getpixel((0, 0))
        except Exception as e:
            raise RuntimeError(f"Generated image data appears to be corrupted: {str(e)}") from e
    
    def _render_chart(self, song_data: SongData, layout_info: LayoutInfo, image_renderer: ImageRenderer) -> Image.Image:
        """
        Render the complete chart image using the image renderer.
        
        Args:
            song_data: The song data to render
            layout_info: Layout calculations for the chart
            image_renderer: The image renderer instance
            
        Returns:
            PIL Image object containing the rendered chart
        """
        # Create blank image
        image = image_renderer.create_image()
        
        # Render title
        image_renderer.render_title(image, song_data.title, layout_info.title_position)
        
        # Get all fingering patterns
        fingering_patterns = self.fingering_mapper.get_all_patterns()
        
        # Render each row of notes
        for row_index, note_line in enumerate(song_data.note_lines):
            if not note_line:  # Skip empty lines
                continue
                
            # Calculate Y position for this row
            y_position = self.get_note_row_position(layout_info, row_index)
            
            # Render the row
            image_renderer.render_note_row(image, note_line, fingering_patterns, y_position)
        
        return image
    
    def get_note_positions_in_row(self, layout: LayoutInfo, num_notes: int) -> list[Tuple[int, int]]:
        """
        Calculate the X positions for notes within a row.
        
        Args:
            layout: The layout information for the chart
            num_notes: Number of notes in this row
            
        Returns:
            List of (x, y) tuples for note positions (y will be 0, to be set by caller)
        """
        if num_notes == 0:
            return []
        
        # Calculate total content width for this row
        content_width = (num_notes * layout.diagram_size + 
                        (num_notes - 1) * layout.note_spacing)
        
        # Center the row horizontally
        start_x = (layout.image_width - content_width) // 2
        
        positions = []
        for i in range(num_notes):
            x = start_x + (i * (layout.diagram_size + layout.note_spacing))
            positions.append((x, 0))  # Y coordinate to be set by caller
        
        return positions