"""
Fingering pattern mapping for 4-hole ocarina notes.

This module provides the FingeringMapper class that maps note letters to their
corresponding hole patterns based on the standard 4-hole ocarina fingering chart.
"""

from typing import Dict, List, Optional
from .models import FingeringPattern


class FingeringMapper:
    """
    Maps ocarina notes to their fingering patterns.
    
    Provides lookup functionality for converting note letters into the corresponding
    hole patterns for a 4-hole ocarina. Patterns are based on standard fingering
    charts where holes are arranged as:
    
    [top_left]    [top_right]
    [bottom_left] [bottom_right]
    
    True = covered hole, False = open hole
    """
    
    def __init__(self):
        """Initialize the fingering mapper with standard 4-hole ocarina patterns."""
        self._patterns: Dict[str, List[bool]] = {
            # F: All holes covered
            'F': [True, True, True, True],
            # G: Top-left, bottom-left, bottom-middle covered
            'G': [True, False, True, True],
            # A: Top-left, top-right, bottom-left covered (3 holes)
            'A': [True, True, True, False],
            # Bb: Top-left, bottom-left covered (2 holes)
            'Bb': [True, False, True, False],
            # C: Bottom-left and bottom-right covered
            'C': [False, False, True, True],
            # D: Only bottom-left covered
            'D': [False, False, True, False],
            # E: Only top-right covered
            'E': [False, True, False, False],
            # F (high): All holes open
            'F_high': [False, False, False, False]
        }
        
        # Create FingeringPattern objects for validation
        self._fingering_patterns: Dict[str, FingeringPattern] = {}
        for note, holes in self._patterns.items():
            # Handle the high F case - use 'F' as the note name for the pattern
            pattern_note = 'F' if note == 'F_high' else note
            self._fingering_patterns[note] = FingeringPattern(note=pattern_note, holes=holes)
    
    def get_fingering_pattern(self, note: str) -> List[bool]:
        """
        Get the fingering pattern for a specific note.
        
        Args:
            note: The note letter (F, G, A, Bb, C, D, E, F)
                 Note: F can represent both low F and high F depending on context
        
        Returns:
            List of 4 boolean values representing hole states
            [top_left, top_right, bottom_left, bottom_right]
            True = covered, False = open
            
        Raises:
            ValueError: If the note is not supported
        """
        if not self.is_supported_note(note):
            supported = list(self.get_supported_notes())
            raise ValueError(f"Unsupported note '{note}'. Supported notes: {supported}")
        
        # For now, treat all F notes as low F (all covered)
        # This can be enhanced later to distinguish between low and high F
        if note == 'F':
            return self._patterns['F'].copy()
        
        return self._patterns[note].copy()
    
    def get_all_patterns(self) -> Dict[str, List[bool]]:
        """
        Get all available fingering patterns.
        
        Returns:
            Dictionary mapping note names to their hole patterns
        """
        # Return a copy to prevent external modification
        result = {}
        for note, pattern in self._patterns.items():
            # Skip F_high in the public interface for now
            if note != 'F_high':
                result[note] = pattern.copy()
        return result
    
    def is_supported_note(self, note: str) -> bool:
        """
        Check if a note is supported by the fingering mapper.
        
        Args:
            note: The note letter to check
            
        Returns:
            True if the note is supported, False otherwise
        """
        return note in self._patterns and note != 'F_high'
    
    def get_supported_notes(self) -> set:
        """
        Get the set of all supported note letters.
        
        Returns:
            Set of supported note strings
        """
        return {note for note in self._patterns.keys() if note != 'F_high'}
    
    def validate_note_sequence(self, notes: List[str]) -> List[str]:
        """
        Validate a sequence of notes and return any invalid ones.
        
        Args:
            notes: List of note strings to validate
            
        Returns:
            List of invalid note strings (empty if all are valid)
        """
        invalid_notes = []
        for note in notes:
            if not self.is_supported_note(note):
                invalid_notes.append(note)
        return invalid_notes