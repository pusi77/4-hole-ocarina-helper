"""
Core data models for the ocarina chart generator.

This module contains the dataclasses that represent the main data structures
used throughout the application for song data, layout information, and
fingering patterns.
"""

from dataclasses import dataclass
from typing import List, Tuple


@dataclass
class SongData:
    """
    Represents a song with its title and note sequences.
    
    Attributes:
        title: The song title from the first line of input
        note_lines: List of note sequences, where each sequence is a list of note strings
    """
    title: str
    note_lines: List[List[str]]
    
    def get_total_notes(self) -> int:
        """
        Calculate the total number of notes across all lines.
        
        Returns:
            Total count of notes in the song
        """
        return sum(len(line) for line in self.note_lines)
    
    def get_max_line_length(self) -> int:
        """
        Find the maximum number of notes in any single line.
        
        Returns:
            Maximum number of notes in a single line, or 0 if no lines exist
        """
        if not self.note_lines:
            return 0
        return max(len(line) for line in self.note_lines)


@dataclass
class LayoutInfo:
    """
    Contains layout calculations for image generation.
    
    Attributes:
        image_width: Total width of the generated image in pixels
        image_height: Total height of the generated image in pixels
        title_position: (x, y) coordinates for title placement
        note_spacing: Horizontal spacing between notes in pixels
        row_spacing: Vertical spacing between rows in pixels
        diagram_size: Size of each fingering diagram in pixels
    """
    image_width: int
    image_height: int
    title_position: Tuple[int, int]
    note_spacing: int
    row_spacing: int
    diagram_size: int


@dataclass
class FingeringPattern:
    """
    Represents a fingering pattern for a specific note.
    
    Attributes:
        note: The note letter (F, G, A, Bb, C, D, E, F)
        holes: List of 4 boolean values representing hole states
               [top_left, top_right, bottom_left, bottom_right]
               True = covered, False = open
    """
    note: str
    holes: List[bool]
    
    def __post_init__(self):
        """Validate the fingering pattern after initialization."""
        if len(self.holes) != 4:
            raise ValueError(f"Fingering pattern must have exactly 4 holes, got {len(self.holes)}")
        
        valid_notes = {'F', 'G', 'A', 'Bb', 'C', 'D', 'E'}
        if self.note not in valid_notes:
            raise ValueError(f"Invalid note '{self.note}'. Must be one of: {valid_notes}")
    
    def is_covered(self, hole_index: int) -> bool:
        """
        Check if a specific hole is covered.
        
        Args:
            hole_index: Index of the hole (0-3)
                       0: top_left, 1: top_right, 2: bottom_left, 3: bottom_right
        
        Returns:
            True if the hole is covered, False if open
            
        Raises:
            IndexError: If hole_index is not in range 0-3
        """
        if not 0 <= hole_index <= 3:
            raise IndexError(f"Hole index must be 0-3, got {hole_index}")
        return self.holes[hole_index]