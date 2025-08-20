"""
File parsing functionality for the ocarina chart generator.

This module handles reading and parsing input text files containing song titles
and note sequences, with comprehensive validation and error handling.
"""

import os
from typing import List, Set
from .models import SongData


class FileParsingError(Exception):
    """Custom exception for file parsing errors."""
    pass


class FileParser:
    """
    Handles parsing of input text files containing song data.
    
    Expected file format:
    - First line: Song title
    - Subsequent lines: Note sequences (space-separated notes)
    
    Supported notes: F, G, A, Bb, C, D, E, F (high)
    Note: 'B' is automatically converted to 'Bb' since 4-hole ocarina doesn't have natural B
    """
    
    # Valid notes for 4-hole ocarina
    VALID_NOTES: Set[str] = {'F', 'G', 'A', 'Bb', 'C', 'D', 'E'}
    
    def parse_song_file(self, filepath: str) -> SongData:
        """
        Parse a song file and return structured song data.
        
        Args:
            filepath: Path to the input text file
            
        Returns:
            SongData object containing title and note sequences
            
        Raises:
            FileParsingError: If file doesn't exist, is empty, malformed, or contains invalid notes
        """
        # Validate file existence first, before trying to read
        if not os.path.exists(filepath):
            raise FileParsingError(f"Input file does not exist: {filepath}")
        
        if not os.path.isfile(filepath):
            raise FileParsingError(f"Path is not a file: {filepath}")
        
        try:
            with open(filepath, 'r', encoding='utf-8') as file:
                raw_lines = file.readlines()
        except IOError as e:
            raise FileParsingError(f"Error reading file {filepath}: {str(e)}")
        
        # Strip whitespace but keep track of original line count
        lines = [line.strip() for line in raw_lines]
        non_empty_lines = [line for line in lines if line]
        
        if not non_empty_lines:
            raise FileParsingError(
                "Input file is empty or contains no valid content. "
                "Expected format: First line should be the song title, "
                "followed by lines containing space-separated notes (F, G, A, Bb, C, D, E)."
            )
        
        # Extract title from first non-empty line
        title = non_empty_lines[0]
        
        # Check if we have any lines after the title (even if they're empty)
        if len(raw_lines) < 2:
            raise FileParsingError(
                "Input file must contain at least a title and one line of notes. "
                "Expected format: First line should be the song title, "
                "followed by lines containing space-separated notes (F, G, A, Bb, C, D, E)."
            )
        
        # Parse note sequences from remaining non-empty lines
        note_lines = []
        note_line_content = non_empty_lines[1:] if len(non_empty_lines) > 1 else []
        
        for line_num, line in enumerate(note_line_content, start=2):
            notes = self._parse_note_line(line, line_num)
            if notes:  # Only add non-empty note lines
                note_lines.append(notes)
        
        # Check if we have any valid note sequences
        if not note_lines:
            raise FileParsingError(
                "No valid note sequences found in file. "
                "Each line after the title should contain space-separated notes (F, G, A, Bb, C, D, E)."
            )
        
        return SongData(title=title, note_lines=note_lines)
    
    def _parse_note_line(self, line: str, line_num: int) -> List[str]:
        """
        Parse a single line of notes and validate each note.
        
        Args:
            line: The line containing space-separated notes
            line_num: Line number for error reporting (1-based)
            
        Returns:
            List of validated note strings
            
        Raises:
            FileParsingError: If any note in the line is invalid
        """
        notes = line.split()
        
        # Convert notes and validate
        converted_notes = []
        for note_pos, note in enumerate(notes, start=1):
            # Convert B to Bb (since 4-hole ocarina doesn't have natural B)
            converted_note = self._convert_note(note)
            
            if not self.validate_note(converted_note):
                valid_notes_str = ', '.join(sorted(self.VALID_NOTES))
                original_note_info = f" (converted from '{note}')" if note != converted_note else ""
                raise FileParsingError(
                    f"Invalid note '{converted_note}'{original_note_info} found at line {line_num}, position {note_pos}. "
                    f"Valid notes are: {valid_notes_str}. Note: 'B' is automatically converted to 'Bb'."
                )
            
            converted_notes.append(converted_note)
        
        return converted_notes
    
    def validate_note(self, note: str) -> bool:
        """
        Validate if a note string is supported.
        
        Args:
            note: The note string to validate
            
        Returns:
            True if the note is valid, False otherwise
        """
        return note in self.VALID_NOTES
    
    def _convert_note(self, note: str) -> str:
        """
        Convert note names to their ocarina equivalents.
        
        Args:
            note: The input note string
            
        Returns:
            Converted note string (B -> Bb, others unchanged)
        """
        # Convert B to Bb since 4-hole ocarina doesn't have natural B
        if note == 'B':
            return 'Bb'
        return note
    
    def validate_notes(self, notes: List[str]) -> bool:
        """
        Validate a list of notes.
        
        Args:
            notes: List of note strings to validate
            
        Returns:
            True if all notes are valid, False otherwise
        """
        return all(self.validate_note(note) for note in notes)