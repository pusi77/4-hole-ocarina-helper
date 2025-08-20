"""
Unit tests for the core data models.

Tests the SongData, LayoutInfo, and FingeringPattern dataclasses
to ensure proper validation and method functionality.
"""

import pytest
from ocarina_chart_generator.models import SongData, LayoutInfo, FingeringPattern


class TestSongData:
    """Test cases for the SongData dataclass."""
    
    def test_song_data_creation(self):
        """Test basic SongData creation with valid data."""
        song = SongData(
            title="Test Song",
            note_lines=[["F", "G", "A"], ["C", "D"]]
        )
        assert song.title == "Test Song"
        assert song.note_lines == [["F", "G", "A"], ["C", "D"]]
    
    def test_get_total_notes_multiple_lines(self):
        """Test total note count calculation with multiple lines."""
        song = SongData(
            title="Multi-line Song",
            note_lines=[["F", "G", "A"], ["C", "D"], ["E"]]
        )
        assert song.get_total_notes() == 6
    
    def test_get_total_notes_single_line(self):
        """Test total note count with single line."""
        song = SongData(
            title="Single Line",
            note_lines=[["F", "G", "A", "Bb", "C"]]
        )
        assert song.get_total_notes() == 5
    
    def test_get_total_notes_empty_lines(self):
        """Test total note count with empty note lines."""
        song = SongData(title="Empty Song", note_lines=[])
        assert song.get_total_notes() == 0
    
    def test_get_total_notes_with_empty_line(self):
        """Test total note count with some empty lines mixed in."""
        song = SongData(
            title="Mixed Lines",
            note_lines=[["F", "G"], [], ["A", "Bb", "C"]]
        )
        assert song.get_total_notes() == 5
    
    def test_get_max_line_length_multiple_lines(self):
        """Test max line length calculation with varying line lengths."""
        song = SongData(
            title="Varying Lengths",
            note_lines=[["F"], ["G", "A", "Bb"], ["C", "D"]]
        )
        assert song.get_max_line_length() == 3
    
    def test_get_max_line_length_equal_lines(self):
        """Test max line length with equal length lines."""
        song = SongData(
            title="Equal Lines",
            note_lines=[["F", "G"], ["A", "Bb"], ["C", "D"]]
        )
        assert song.get_max_line_length() == 2
    
    def test_get_max_line_length_empty_lines(self):
        """Test max line length with no lines."""
        song = SongData(title="No Lines", note_lines=[])
        assert song.get_max_line_length() == 0
    
    def test_get_max_line_length_with_empty_line(self):
        """Test max line length with empty lines mixed in."""
        song = SongData(
            title="With Empty",
            note_lines=[["F", "G", "A"], [], ["Bb"]]
        )
        assert song.get_max_line_length() == 3


class TestLayoutInfo:
    """Test cases for the LayoutInfo dataclass."""
    
    def test_layout_info_creation(self):
        """Test basic LayoutInfo creation with valid data."""
        layout = LayoutInfo(
            image_width=800,
            image_height=600,
            title_position=(400, 50),
            note_spacing=60,
            row_spacing=80,
            diagram_size=40
        )
        assert layout.image_width == 800
        assert layout.image_height == 600
        assert layout.title_position == (400, 50)
        assert layout.note_spacing == 60
        assert layout.row_spacing == 80
        assert layout.diagram_size == 40
    
    def test_layout_info_with_zero_values(self):
        """Test LayoutInfo with zero values (edge case)."""
        layout = LayoutInfo(
            image_width=0,
            image_height=0,
            title_position=(0, 0),
            note_spacing=0,
            row_spacing=0,
            diagram_size=0
        )
        assert layout.image_width == 0
        assert layout.image_height == 0
        assert layout.title_position == (0, 0)


class TestFingeringPattern:
    """Test cases for the FingeringPattern dataclass."""
    
    def test_fingering_pattern_creation_valid(self):
        """Test creating valid fingering patterns."""
        pattern = FingeringPattern(note="F", holes=[True, True, True, True])
        assert pattern.note == "F"
        assert pattern.holes == [True, True, True, True]
    
    def test_fingering_pattern_all_notes(self):
        """Test creating patterns for all valid notes."""
        valid_notes = ['F', 'G', 'A', 'Bb', 'C', 'D', 'E']
        for note in valid_notes:
            pattern = FingeringPattern(note=note, holes=[True, False, True, False])
            assert pattern.note == note
    
    def test_fingering_pattern_invalid_note(self):
        """Test that invalid notes raise ValueError."""
        with pytest.raises(ValueError, match="Invalid note 'X'"):
            FingeringPattern(note="X", holes=[True, False, True, False])
    
    def test_fingering_pattern_invalid_hole_count_too_few(self):
        """Test that too few holes raises ValueError."""
        with pytest.raises(ValueError, match="must have exactly 4 holes, got 3"):
            FingeringPattern(note="F", holes=[True, False, True])
    
    def test_fingering_pattern_invalid_hole_count_too_many(self):
        """Test that too many holes raises ValueError."""
        with pytest.raises(ValueError, match="must have exactly 4 holes, got 5"):
            FingeringPattern(note="F", holes=[True, False, True, False, True])
    
    def test_is_covered_valid_indices(self):
        """Test is_covered method with valid hole indices."""
        pattern = FingeringPattern(note="G", holes=[True, False, True, False])
        assert pattern.is_covered(0) is True   # top_left
        assert pattern.is_covered(1) is False  # top_right
        assert pattern.is_covered(2) is True   # bottom_left
        assert pattern.is_covered(3) is False  # bottom_right
    
    def test_is_covered_invalid_index_negative(self):
        """Test is_covered with negative index raises IndexError."""
        pattern = FingeringPattern(note="F", holes=[True, True, True, True])
        with pytest.raises(IndexError, match="Hole index must be 0-3, got -1"):
            pattern.is_covered(-1)
    
    def test_is_covered_invalid_index_too_high(self):
        """Test is_covered with index too high raises IndexError."""
        pattern = FingeringPattern(note="F", holes=[True, True, True, True])
        with pytest.raises(IndexError, match="Hole index must be 0-3, got 4"):
            pattern.is_covered(4)
    
    def test_fingering_pattern_all_covered(self):
        """Test pattern with all holes covered."""
        pattern = FingeringPattern(note="F", holes=[True, True, True, True])
        for i in range(4):
            assert pattern.is_covered(i) is True
    
    def test_fingering_pattern_all_open(self):
        """Test pattern with all holes open."""
        pattern = FingeringPattern(note="F", holes=[False, False, False, False])
        for i in range(4):
            assert pattern.is_covered(i) is False
    
    def test_fingering_pattern_mixed_holes(self):
        """Test pattern with mixed hole states."""
        pattern = FingeringPattern(note="A", holes=[True, False, True, False])
        assert pattern.is_covered(0) is True
        assert pattern.is_covered(1) is False
        assert pattern.is_covered(2) is True
        assert pattern.is_covered(3) is False