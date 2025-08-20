"""
Unit tests for the FingeringMapper class.

Tests verify that all fingering patterns match the reference image specifications
and that the mapper correctly handles note validation and lookup operations.
"""

import unittest
from ocarina_chart_generator.fingering_mapper import FingeringMapper
from ocarina_chart_generator.models import FingeringPattern


class TestFingeringMapper(unittest.TestCase):
    """Test cases for the FingeringMapper class."""
    
    def setUp(self):
        """Set up test fixtures before each test method."""
        self.mapper = FingeringMapper()
    
    def test_initialization(self):
        """Test that FingeringMapper initializes correctly."""
        self.assertIsInstance(self.mapper, FingeringMapper)
        
        # Verify all expected patterns are loaded
        supported_notes = self.mapper.get_supported_notes()
        expected_notes = {'F', 'G', 'A', 'Bb', 'C', 'D', 'E'}
        self.assertEqual(supported_notes, expected_notes)
    
    def test_note_f_pattern(self):
        """Test fingering pattern for note F (all holes covered)."""
        pattern = self.mapper.get_fingering_pattern('F')
        expected = [True, True, True, True]  # All covered
        self.assertEqual(pattern, expected)
    
    def test_note_g_pattern(self):
        """Test fingering pattern for note G."""
        pattern = self.mapper.get_fingering_pattern('G')
        expected = [True, False, True, True]  # Top-left, bottom-left, bottom-right covered
        self.assertEqual(pattern, expected)
    
    def test_note_a_pattern(self):
        """Test fingering pattern for note A."""
        pattern = self.mapper.get_fingering_pattern('A')
        expected = [True, False, True, False]  # Top-left, bottom-left covered
        self.assertEqual(pattern, expected)
    
    def test_note_bb_pattern(self):
        """Test fingering pattern for note Bb."""
        pattern = self.mapper.get_fingering_pattern('Bb')
        expected = [True, False, False, False]  # Only top-left covered
        self.assertEqual(pattern, expected)
    
    def test_note_c_pattern(self):
        """Test fingering pattern for note C."""
        pattern = self.mapper.get_fingering_pattern('C')
        expected = [False, False, True, True]  # Bottom-left, bottom-right covered
        self.assertEqual(pattern, expected)
    
    def test_note_d_pattern(self):
        """Test fingering pattern for note D."""
        pattern = self.mapper.get_fingering_pattern('D')
        expected = [False, False, True, False]  # Only bottom-left covered
        self.assertEqual(pattern, expected)
    
    def test_note_e_pattern(self):
        """Test fingering pattern for note E."""
        pattern = self.mapper.get_fingering_pattern('E')
        expected = [False, True, False, False]  # Only top-right covered
        self.assertEqual(pattern, expected)
    
    def test_get_fingering_pattern_returns_copy(self):
        """Test that get_fingering_pattern returns a copy, not reference."""
        pattern1 = self.mapper.get_fingering_pattern('F')
        pattern2 = self.mapper.get_fingering_pattern('F')
        
        # Modify one pattern
        pattern1[0] = False
        
        # Verify the other is unchanged
        self.assertTrue(pattern2[0])
        
        # Verify original pattern is unchanged
        pattern3 = self.mapper.get_fingering_pattern('F')
        self.assertTrue(pattern3[0])
    
    def test_unsupported_note_raises_error(self):
        """Test that unsupported notes raise ValueError."""
        with self.assertRaises(ValueError) as context:
            self.mapper.get_fingering_pattern('X')
        
        self.assertIn("Unsupported note 'X'", str(context.exception))
        self.assertIn("Supported notes:", str(context.exception))
    
    def test_empty_note_raises_error(self):
        """Test that empty note string raises ValueError."""
        with self.assertRaises(ValueError):
            self.mapper.get_fingering_pattern('')
    
    def test_case_sensitive_notes(self):
        """Test that note lookup is case sensitive."""
        # Valid uppercase
        pattern = self.mapper.get_fingering_pattern('F')
        self.assertEqual(len(pattern), 4)
        
        # Invalid lowercase should raise error
        with self.assertRaises(ValueError):
            self.mapper.get_fingering_pattern('f')
    
    def test_is_supported_note(self):
        """Test the is_supported_note method."""
        # Valid notes
        valid_notes = ['F', 'G', 'A', 'Bb', 'C', 'D', 'E']
        for note in valid_notes:
            self.assertTrue(self.mapper.is_supported_note(note))
        
        # Invalid notes
        invalid_notes = ['X', 'f', 'g', '', 'F#', 'Ab']
        for note in invalid_notes:
            self.assertFalse(self.mapper.is_supported_note(note))
    
    def test_get_supported_notes(self):
        """Test get_supported_notes returns correct set."""
        supported = self.mapper.get_supported_notes()
        expected = {'F', 'G', 'A', 'Bb', 'C', 'D', 'E'}
        self.assertEqual(supported, expected)
        self.assertIsInstance(supported, set)
    
    def test_get_all_patterns(self):
        """Test get_all_patterns returns all patterns."""
        all_patterns = self.mapper.get_all_patterns()
        
        # Check that all expected notes are present
        expected_notes = {'F', 'G', 'A', 'Bb', 'C', 'D', 'E'}
        self.assertEqual(set(all_patterns.keys()), expected_notes)
        
        # Check that each pattern has 4 holes
        for note, pattern in all_patterns.items():
            self.assertEqual(len(pattern), 4)
            self.assertIsInstance(pattern, list)
            # All elements should be boolean
            for hole in pattern:
                self.assertIsInstance(hole, bool)
    
    def test_get_all_patterns_returns_copies(self):
        """Test that get_all_patterns returns copies of patterns."""
        all_patterns1 = self.mapper.get_all_patterns()
        all_patterns2 = self.mapper.get_all_patterns()
        
        # Modify one pattern
        all_patterns1['F'][0] = False
        
        # Verify the other is unchanged
        self.assertTrue(all_patterns2['F'][0])
    
    def test_validate_note_sequence_valid_notes(self):
        """Test validate_note_sequence with all valid notes."""
        valid_sequence = ['F', 'G', 'A', 'Bb', 'C', 'D', 'E']
        invalid_notes = self.mapper.validate_note_sequence(valid_sequence)
        self.assertEqual(invalid_notes, [])
    
    def test_validate_note_sequence_invalid_notes(self):
        """Test validate_note_sequence with some invalid notes."""
        mixed_sequence = ['F', 'X', 'G', 'Y', 'A']
        invalid_notes = self.mapper.validate_note_sequence(mixed_sequence)
        self.assertEqual(invalid_notes, ['X', 'Y'])
    
    def test_validate_note_sequence_empty_list(self):
        """Test validate_note_sequence with empty list."""
        invalid_notes = self.mapper.validate_note_sequence([])
        self.assertEqual(invalid_notes, [])
    
    def test_validate_note_sequence_all_invalid(self):
        """Test validate_note_sequence with all invalid notes."""
        invalid_sequence = ['X', 'Y', 'Z']
        invalid_notes = self.mapper.validate_note_sequence(invalid_sequence)
        self.assertEqual(invalid_notes, ['X', 'Y', 'Z'])
    
    def test_pattern_consistency_with_reference_image(self):
        """Test that all patterns match the reference image specifications."""
        # Based on design document specifications:
        
        # F: All holes covered (darkest fingering)
        f_pattern = self.mapper.get_fingering_pattern('F')
        self.assertEqual(f_pattern, [True, True, True, True])
        
        # G: Top-left, bottom-left, bottom-right covered
        g_pattern = self.mapper.get_fingering_pattern('G')
        self.assertEqual(g_pattern, [True, False, True, True])
        
        # A: Top-left, bottom-left covered
        a_pattern = self.mapper.get_fingering_pattern('A')
        self.assertEqual(a_pattern, [True, False, True, False])
        
        # Bb: Only top-left covered
        bb_pattern = self.mapper.get_fingering_pattern('Bb')
        self.assertEqual(bb_pattern, [True, False, False, False])
        
        # C: Bottom-left, bottom-right covered
        c_pattern = self.mapper.get_fingering_pattern('C')
        self.assertEqual(c_pattern, [False, False, True, True])
        
        # D: Only bottom-left covered
        d_pattern = self.mapper.get_fingering_pattern('D')
        self.assertEqual(d_pattern, [False, False, True, False])
        
        # E: Only top-right covered
        e_pattern = self.mapper.get_fingering_pattern('E')
        self.assertEqual(e_pattern, [False, True, False, False])
    
    def test_pattern_uniqueness(self):
        """Test that each note has a unique fingering pattern."""
        all_patterns = self.mapper.get_all_patterns()
        pattern_tuples = [tuple(pattern) for pattern in all_patterns.values()]
        
        # Convert to set to check for duplicates
        unique_patterns = set(pattern_tuples)
        
        # Should have same number of unique patterns as total patterns
        self.assertEqual(len(unique_patterns), len(pattern_tuples))
    
    def test_hole_position_mapping(self):
        """Test that hole positions are correctly mapped."""
        # Test a specific pattern to verify hole position interpretation
        # Using note 'E' which should only have top-right hole covered
        e_pattern = self.mapper.get_fingering_pattern('E')
        
        # Hole positions: [top_left, top_right, bottom_left, bottom_right]
        self.assertFalse(e_pattern[0])  # top_left should be open
        self.assertTrue(e_pattern[1])   # top_right should be covered
        self.assertFalse(e_pattern[2])  # bottom_left should be open
        self.assertFalse(e_pattern[3])  # bottom_right should be open


if __name__ == '__main__':
    unittest.main()