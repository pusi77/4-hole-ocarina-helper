"""
Image rendering functionality for ocarina fingering charts.

This module provides the ImageRenderer class that creates visual fingering diagrams
using the Pillow (PIL) library. It handles drawing circles for holes, text labels,
and managing the overall image composition.
"""

import os
import re
from typing import Tuple, List, Dict, Optional
from PIL import Image, ImageDraw, ImageFont
from .models import LayoutInfo


class ImageRenderer:
    """
    Handles image creation and rendering for ocarina fingering charts.
    
    Uses PIL (Pillow) to create images with fingering diagrams, note labels,
    and song titles. Manages drawing operations for circles, text, and layout.
    """
    
    def __init__(self, layout_info: LayoutInfo):
        """
        Initialize the image renderer with layout information.
        
        Args:
            layout_info: Layout calculations for image dimensions and spacing
        """
        self.layout_info = layout_info
        self.circle_radius = layout_info.diagram_size // 4  # Circle size relative to diagram size
        self.font_size = 14
        self.title_font_size = 18
        
        # Colors
        self.background_color = "white"
        self.circle_fill_color = "black"
        self.circle_outline_color = "black"
        self.text_color = "black"
        
        # Try to load a font, fall back to default if not available
        try:
            self.font = ImageFont.truetype("arial.ttf", self.font_size)
            self.title_font = ImageFont.truetype("arial.ttf", self.title_font_size)
        except (OSError, IOError):
            # Fall back to default font if Arial is not available
            self.font = ImageFont.load_default()
            self.title_font = ImageFont.load_default()
    
    def create_image(self) -> Image.Image:
        """
        Create a new blank image with the specified dimensions.
        
        Returns:
            PIL Image object with white background
        """
        return Image.new(
            "RGB", 
            (self.layout_info.image_width, self.layout_info.image_height), 
            self.background_color
        )
    
    def render_fingering_diagram(self, image: Image.Image, pattern: List[bool], position: Tuple[int, int]) -> None:
        """
        Render a fingering diagram at the specified position.
        
        Draws 4 circles arranged in a 2x2 grid representing the ocarina holes.
        Filled circles indicate covered holes, empty circles indicate open holes.
        
        Args:
            image: PIL Image object to draw on
            pattern: List of 4 boolean values [top_left, top_right, bottom_left, bottom_right]
                    True = covered (filled circle), False = open (empty circle)
            position: (x, y) coordinates for the top-left corner of the diagram
        """
        # Validate inputs
        if not image:
            raise ValueError("Image cannot be None")
        
        if not isinstance(image, Image.Image):
            raise ValueError(f"Expected PIL Image object, got {type(image)}")
        
        if not pattern:
            raise ValueError("Pattern cannot be None or empty")
        
        if len(pattern) != 4:
            raise ValueError(f"Pattern must have exactly 4 holes, got {len(pattern)}")
        
        if not isinstance(position, (tuple, list)) or len(position) != 2:
            raise ValueError(f"Position must be a tuple/list of 2 coordinates, got {position}")
        
        try:
            x, y = position
            x, y = int(x), int(y)
        except (ValueError, TypeError) as e:
            raise ValueError(f"Position coordinates must be numeric, got {position}") from e
        
        # Validate position is within image bounds
        img_width, img_height = image.size
        diagram_width, diagram_height = self.get_diagram_dimensions()
        
        if x < 0 or y < 0 or x + diagram_width > img_width or y + diagram_height > img_height:
            raise ValueError(
                f"Diagram position ({x}, {y}) with size ({diagram_width}, {diagram_height}) "
                f"is outside image bounds ({img_width}, {img_height})"
            )
        
        try:
            draw = ImageDraw.Draw(image)
        except Exception as e:
            raise RuntimeError(f"Failed to create drawing context: {str(e)}") from e
        
        # Calculate circle positions within the diagram
        # Arrange as 2x2 grid with some spacing
        spacing = self.circle_radius // 2
        circle_positions = [
            # Top row
            (x, y),  # top_left
            (x + self.circle_radius * 2 + spacing, y),  # top_right
            # Bottom row  
            (x, y + self.circle_radius * 2 + spacing),  # bottom_left
            (x + self.circle_radius * 2 + spacing, y + self.circle_radius * 2 + spacing)  # bottom_right
        ]
        
        # Draw each circle with error handling
        for i, (is_covered, (cx, cy)) in enumerate(zip(pattern, circle_positions)):
            try:
                # Calculate circle bounds
                left = cx
                top = cy
                right = cx + self.circle_radius * 2
                bottom = cy + self.circle_radius * 2
                
                if is_covered:
                    # Filled circle for covered holes
                    draw.ellipse(
                        [left, top, right, bottom],
                        fill=self.circle_fill_color,
                        outline=self.circle_outline_color,
                        width=2
                    )
                else:
                    # Empty circle for open holes
                    draw.ellipse(
                        [left, top, right, bottom],
                        fill=self.background_color,
                        outline=self.circle_outline_color,
                        width=2
                    )
            except Exception as e:
                raise RuntimeError(f"Failed to draw circle {i} at position ({cx}, {cy}): {str(e)}") from e
    
    def render_note_label(self, image: Image.Image, note: str, position: Tuple[int, int]) -> None:
        """
        Render a note label below a fingering diagram.
        
        Args:
            image: PIL Image object to draw on
            note: Note letter to display (F, G, A, Bb, C, D, E)
            position: (x, y) coordinates for the center of the text
        """
        draw = ImageDraw.Draw(image)
        
        # Get text dimensions for centering
        bbox = draw.textbbox((0, 0), note, font=self.font)
        text_width = bbox[2] - bbox[0]
        text_height = bbox[3] - bbox[1]
        
        # Calculate centered position
        text_x = position[0] - text_width // 2
        text_y = position[1] - text_height // 2
        
        # Draw the text
        draw.text(
            (text_x, text_y),
            note,
            fill=self.text_color,
            font=self.font
        )
    
    def render_title(self, image: Image.Image, title: str, position: Tuple[int, int]) -> None:
        """
        Render the song title at the specified position.
        
        Args:
            image: PIL Image object to draw on
            title: Song title text to display
            position: (x, y) coordinates for the center of the title
        """
        draw = ImageDraw.Draw(image)
        
        # Get text dimensions for centering
        bbox = draw.textbbox((0, 0), title, font=self.title_font)
        text_width = bbox[2] - bbox[0]
        text_height = bbox[3] - bbox[1]
        
        # Calculate centered position
        text_x = position[0] - text_width // 2
        text_y = position[1] - text_height // 2
        
        # Draw the title
        draw.text(
            (text_x, text_y),
            title,
            fill=self.text_color,
            font=self.title_font
        )
    
    def render_note_row(self, image: Image.Image, notes: List[str], fingering_patterns: Dict[str, List[bool]], y_position: int) -> None:
        """
        Render a horizontal row of notes with their fingering diagrams and labels.
        
        Args:
            image: PIL Image object to draw on
            notes: List of note strings to render in the row
            fingering_patterns: Dictionary mapping notes to their hole patterns
            y_position: Y coordinate for the top of the row
        """
        # Validate inputs
        if not image:
            raise ValueError("Image cannot be None")
        
        if not isinstance(image, Image.Image):
            raise ValueError(f"Expected PIL Image object, got {type(image)}")
        
        if notes is None:
            raise ValueError("Notes list cannot be None")
        
        if not notes:
            return  # Empty list is valid, just return early
        
        if not isinstance(notes, list):
            raise ValueError(f"Notes must be a list, got {type(notes)}")
        
        if fingering_patterns is None:
            raise ValueError("Fingering patterns dictionary cannot be None")
        
        if not isinstance(fingering_patterns, dict):
            raise ValueError(f"Fingering patterns must be a dictionary, got {type(fingering_patterns)}")
        
        try:
            y_position = int(y_position)
        except (ValueError, TypeError) as e:
            raise ValueError(f"Y position must be numeric, got {y_position}") from e
        
        # Validate y_position is within image bounds
        img_width, img_height = image.size
        if y_position < 0 or y_position >= img_height:
            raise ValueError(f"Y position {y_position} is outside image height {img_height}")
        
        try:
            # Calculate starting X position to center the row
            diagram_width, diagram_height = self.get_diagram_dimensions()
            total_row_width = len(notes) * diagram_width + (len(notes) - 1) * self.layout_info.note_spacing
            start_x = (self.layout_info.image_width - total_row_width) // 2
            
            # Validate that the row fits within the image
            if start_x < 0 or start_x + total_row_width > img_width:
                raise ValueError(
                    f"Note row with {len(notes)} notes (width {total_row_width}) "
                    f"does not fit in image width {img_width}"
                )
            
        except Exception as e:
            raise RuntimeError(f"Failed to calculate row layout: {str(e)}") from e
        
        # Render each note in the row
        current_x = start_x
        for note_index, note in enumerate(notes):
            try:
                # Validate note
                if not note or not isinstance(note, str):
                    raise ValueError(f"Note at position {note_index} is invalid: {note}")
                
                # Get the fingering pattern for this note
                if note not in fingering_patterns:
                    available_notes = sorted(fingering_patterns.keys())
                    raise ValueError(
                        f"No fingering pattern found for note '{note}' at position {note_index}. "
                        f"Available notes: {available_notes}"
                    )
                
                pattern = fingering_patterns[note]
                
                # Validate pattern
                if not isinstance(pattern, list) or len(pattern) != 4:
                    raise ValueError(
                        f"Invalid fingering pattern for note '{note}': {pattern}. "
                        "Pattern must be a list of 4 boolean values."
                    )
                
                # Render the fingering diagram
                diagram_position = (current_x, y_position)
                self.render_fingering_diagram(image, pattern, diagram_position)
                
                # Render the note label below the diagram
                label_x = current_x + diagram_width // 2
                label_y = y_position + diagram_height + 10  # 10px spacing below diagram
                label_position = (label_x, label_y)
                self.render_note_label(image, note, label_position)
                
                # Move to next note position
                current_x += diagram_width + self.layout_info.note_spacing
                
            except Exception as e:
                raise RuntimeError(
                    f"Failed to render note '{note}' at position {note_index} in row: {str(e)}"
                ) from e
    
    def generate_filename(self, song_title: str, output_dir: str = ".") -> str:
        """
        Generate a filename based on the song title.
        
        Sanitizes the title to create a valid filename and handles conflicts
        by adding a number suffix if the file already exists.
        
        Args:
            song_title: The song title to use for filename generation
            output_dir: Directory where the file will be saved (default: current directory)
            
        Returns:
            Complete filepath with .png extension that doesn't conflict with existing files
        """
        # Sanitize the title for use as filename
        # Remove or replace invalid filename characters
        sanitized_title = re.sub(r'[<>:"/\\|?*]', '_', song_title.strip())
        
        # Remove multiple consecutive spaces/underscores and replace with single underscore
        sanitized_title = re.sub(r'[\s_]+', '_', sanitized_title)
        
        # Remove leading/trailing underscores and dots
        sanitized_title = sanitized_title.strip('_.')
        
        # If title is empty after sanitization, use default name
        if not sanitized_title:
            sanitized_title = "ocarina_chart"
        
        # Create base filename
        base_filename = f"{sanitized_title}.png"
        filepath = os.path.join(output_dir, base_filename)
        
        # Handle file conflicts by adding number suffix
        counter = 1
        while os.path.exists(filepath):
            filename_with_counter = f"{sanitized_title}_{counter}.png"
            filepath = os.path.join(output_dir, filename_with_counter)
            counter += 1
        
        return filepath
    
    def save_image(self, image: Image.Image, filepath: Optional[str] = None, song_title: Optional[str] = None, output_dir: str = ".") -> str:
        """
        Save the image to a file in PNG format.
        
        Args:
            image: PIL Image object to save
            filepath: Specific path where the image should be saved (optional)
            song_title: Song title to use for automatic filename generation (optional)
            output_dir: Directory for output when using automatic filename generation
            
        Returns:
            The actual filepath where the image was saved
            
        Raises:
            ValueError: If neither filepath nor song_title is provided
            IOError: If the image cannot be saved
        """
        # Validate input parameters
        if not image:
            raise ValueError("Image cannot be None")
        
        if not isinstance(image, Image.Image):
            raise ValueError(f"Expected PIL Image object, got {type(image)}")
        
        # Determine the output filepath
        if filepath is not None:
            output_path = filepath
        elif song_title is not None:
            try:
                output_path = self.generate_filename(song_title, output_dir)
            except Exception as e:
                raise IOError(f"Failed to generate filename from title '{song_title}': {str(e)}") from e
        else:
            raise ValueError("Either filepath or song_title must be provided")
        
        # Validate output path
        try:
            output_path = os.path.abspath(output_path)
        except Exception as e:
            raise IOError(f"Invalid output path '{output_path}': {str(e)}") from e
        
        # Ensure output directory exists
        try:
            output_dir_path = os.path.dirname(output_path) if os.path.dirname(output_path) else output_dir
            os.makedirs(output_dir_path, exist_ok=True)
        except PermissionError as e:
            raise IOError(
                f"Permission denied creating output directory '{output_dir_path}': {str(e)}. "
                "Check directory permissions."
            ) from e
        except OSError as e:
            raise IOError(f"Failed to create output directory '{output_dir_path}': {str(e)}") from e
        
        # Check if we can write to the output directory
        if not os.access(output_dir_path, os.W_OK):
            raise IOError(
                f"Output directory '{output_dir_path}' is not writable. "
                "Check directory permissions."
            )
        
        # Check available disk space (basic check)
        try:
            import shutil
            free_space = shutil.disk_usage(output_dir_path).free
            # Estimate image size (rough calculation: width * height * 4 bytes for RGBA)
            estimated_size = image.size[0] * image.size[1] * 4
            if free_space < estimated_size * 2:  # Leave some buffer
                raise IOError(
                    f"Insufficient disk space. Available: {free_space:,} bytes, "
                    f"estimated needed: {estimated_size:,} bytes."
                )
        except Exception:
            # If we can't check disk space, continue anyway
            pass
        
        # Save the image with comprehensive error handling
        try:
            image.save(output_path, "PNG")
        except PermissionError as e:
            raise IOError(
                f"Permission denied saving to '{output_path}': {str(e)}. "
                "Check file permissions or choose a different location."
            ) from e
        except OSError as e:
            error_msg = str(e)
            if "No space left on device" in error_msg:
                raise IOError(
                    f"Insufficient disk space to save image to '{output_path}'. "
                    "Free up disk space or choose a different location."
                ) from e
            else:
                raise IOError(f"Failed to save image to '{output_path}': {error_msg}") from e
        except Exception as e:
            raise IOError(
                f"Unexpected error saving image to '{output_path}': {str(e)}. "
                "The image data may be corrupted or the file format may not be supported."
            ) from e
        
        # Verify the file was actually created and has content
        try:
            if not os.path.exists(output_path):
                raise IOError(f"Image file was not created at '{output_path}'")
            
            file_size = os.path.getsize(output_path)
            if file_size == 0:
                raise IOError(f"Image file was created but is empty: '{output_path}'")
            
            # Basic validation - try to open the saved file
            try:
                with Image.open(output_path) as saved_image:
                    if saved_image.size != image.size:
                        raise IOError(
                            f"Saved image has incorrect dimensions. "
                            f"Expected: {image.size}, got: {saved_image.size}"
                        )
            except Exception as e:
                raise IOError(f"Saved image file appears to be corrupted: {str(e)}") from e
                
        except IOError:
            # Re-raise IOError as-is
            raise
        except Exception as e:
            raise IOError(f"Failed to verify saved image: {str(e)}") from e
        
        return output_path
    
    def save_chart(self, image: Image.Image, song_title: str, output_dir: str = ".") -> str:
        """
        Save a chart image with automatic filename generation and success reporting.
        
        This is a convenience method that combines filename generation, saving,
        and success confirmation in one call.
        
        Args:
            image: PIL Image object to save
            song_title: Song title to use for filename generation
            output_dir: Directory where the file should be saved (default: current directory)
            
        Returns:
            The filepath where the image was successfully saved
            
        Raises:
            IOError: If the image cannot be saved
        """
        output_path = self.save_image(image, song_title=song_title, output_dir=output_dir)
        
        # Verify the file was actually created and has content
        if not os.path.exists(output_path):
            raise IOError(f"Image file was not created at {output_path}")
        
        file_size = os.path.getsize(output_path)
        if file_size == 0:
            raise IOError(f"Image file was created but is empty: {output_path}")
        
        return output_path
    
    def get_diagram_dimensions(self) -> Tuple[int, int]:
        """
        Get the dimensions of a single fingering diagram.
        
        Returns:
            (width, height) tuple of diagram dimensions in pixels
        """
        # 2 circles wide + spacing between them
        spacing = self.circle_radius // 2
        width = self.circle_radius * 4 + spacing
        # 2 circles tall + spacing between them  
        height = self.circle_radius * 4 + spacing
        return (width, height)
    
    def get_note_label_height(self) -> int:
        """
        Get the height needed for note labels below diagrams.
        
        Returns:
            Height in pixels needed for note labels
        """
        # Create a temporary image to measure text
        temp_img = Image.new("RGB", (100, 100), "white")
        draw = ImageDraw.Draw(temp_img)
        bbox = draw.textbbox((0, 0), "Bb", font=self.font)  # Use "Bb" as it's likely the tallest
        return bbox[3] - bbox[1] + 10  # Add some padding