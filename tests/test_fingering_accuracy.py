"""
Comprehensive tests to verify fingering patterns match reference image exactly.

These tests ensure that all fingering patterns are implemented correctly
according to the standard 4-hole ocarina fingering chart.
"""

import unittest
from ocarina_chart_generator.fingering_mapper import FingeringMapper
from ocarina_chart_generator.models import FingeringPattern


class TestFingeringAccuracy(unittest.TestCase):
    """Test fingering pattern accuracy against reference specifications."""
    
    def setUp(self):
        """Set up test fixtures."""
        self.mapper = FingeringMapper()
        
        # Reference fingering patterns based on standard 4-hole ocarina chart
        # Pattern format: [top_left, top_right, bottom_left, bottom_right]
        # True = covered hole, False = open hole
        self.reference_patterns = {
            'F': [True, True, True, True],     # All holes covered (lowest note)
            'G': [True, False, True, True],    # Top-left, bottom-left, bottom-right
            'A': [True, True, True, False],    # Top-left, top-right, bottom-left (3 holes)
            'Bb': [True, False, True, False],  # Top-left, bottom-left (2 holes)
            'C': [False, False, True, True],   # Bottom-left, bottom-right
            'D': [False, False, True, False],  # Bottom-left only
            'E': [False, True, False, False],  # Top-right only
            # Note: High F would be [False, False, False, False] (all open)
        }
    
    def test_all_reference_patterns_exact_match(self):
        """Test that all fingering patterns match reference exactly."""
        for note, expected_pattern in self.reference_patterns.items():
            with self.subTest(note=note):
                actual_pattern = self.mapper.get_fingering_pattern(note)
                self.assertEqual(
                    actual_pattern, 
                    expected_pattern,
                    f"Fingering pattern for {note} does not match reference.\n"
                    f"Expected: {expected_pattern}\n"
                    f"Actual:   {actual_pattern}"
                )
    
    def test_pattern_consistency_across_calls(self):
        """Test that patterns are consistent across multiple calls."""
        for note in self.reference_patterns.keys():
            with self.subTest(note=note):
                pattern1 = self.mapper.get_fingering_pattern(note)
                pattern2 = self.mapper.get_fingering_pattern(note)
                pattern3 = self.mapper.get_fingering_pattern(note)
                
                self.assertEqual(pattern1, pattern2, f"Pattern for {note} inconsistent between calls")
                self.assertEqual(pattern2, pattern3, f"Pattern for {note} inconsistent between calls")
    
    def test_pattern_immutability(self):
        """Test that returned patterns cannot be modified externally."""
        note = 'F'
        original_pattern = self.mapper.get_fingering_pattern(note)
        
        # Try to modify the returned pattern
        returned_pattern = self.mapper.get_fingering_pattern(note)
        returned_pattern[0] = not returned_pattern[0]  # Flip first hole
        
        # Get pattern again and verify it wasn't affected
        fresh_pattern = self.mapper.get_fingering_pattern(note)
        self.assertEqual(fresh_pattern, original_pattern, 
                        "Pattern should not be affected by external modifications")
    
    def test_f_note_low_register_pattern(self):
        """Test that F note uses low register pattern (all holes covered)."""
        f_pattern = self.mapper.get_fingering_pattern('F')
        expected_low_f = [True, True, True, True]
        
        self.assertEqual(f_pattern, expected_low_f, 
                        "F note should use low register pattern (all holes covered)")
    
    def test_chromatic_progression_logic(self):
        """Test that fingering patterns follow logical chromatic progression."""
        # Test the chromatic sequence: F -> G -> A -> Bb -> C -> D -> E -> (F high)
        notes_sequence = ['F', 'G', 'A', 'Bb', 'C', 'D', 'E']
        patterns = [self.mapper.get_fingering_pattern(note) for note in notes_sequence]
        
        # Verify F (lowest) has most holes covered
        f_pattern = patterns[0]
        self.assertEqual(sum(f_pattern), 4, "F should have all 4 holes covered")
        
        # Verify E (highest in this range) has fewest holes covered
        e_pattern = patterns[-1]
        self.assertEqual(sum(e_pattern), 1, "E should have only 1 hole covered")
        
        # Verify general trend: higher notes tend to have fewer covered holes
        hole_counts = [sum(pattern) for pattern in patterns]
        
        # F should have the most holes covered
        self.assertEqual(hole_counts[0], max(hole_counts), "F should have most holes covered")
        
        # E should have among the fewest holes covered
        self.assertLessEqual(hole_counts[-1], 2, "E should have very few holes covered")
    
    def test_specific_hole_positions(self):
        """Test specific hole positions for each note."""
        # Test F: All holes covered
        f_pattern = self.mapper.get_fingering_pattern('F')
        self.assertTrue(f_pattern[0], "F: Top-left hole should be covered")
        self.assertTrue(f_pattern[1], "F: Top-right hole should be covered")
        self.assertTrue(f_pattern[2], "F: Bottom-left hole should be covered")
        self.assertTrue(f_pattern[3], "F: Bottom-right hole should be covered")
        
        # Test G: Top-left, bottom-left, bottom-right covered
        g_pattern = self.mapper.get_fingering_pattern('G')
        self.assertTrue(g_pattern[0], "G: Top-left hole should be covered")
        self.assertFalse(g_pattern[1], "G: Top-right hole should be open")
        self.assertTrue(g_pattern[2], "G: Bottom-left hole should be covered")
        self.assertTrue(g_pattern[3], "G: Bottom-right hole should be covered")
        
        # Test A: Top-left, top-right, bottom-left covered (3 holes)
        a_pattern = self.mapper.get_fingering_pattern('A')
        self.assertTrue(a_pattern[0], "A: Top-left hole should be covered")
        self.assertTrue(a_pattern[1], "A: Top-right hole should be covered")
        self.assertTrue(a_pattern[2], "A: Bottom-left hole should be covered")
        self.assertFalse(a_pattern[3], "A: Bottom-right hole should be open")
        
        # Test Bb: Top-left, bottom-left covered (2 holes)
        bb_pattern = self.mapper.get_fingering_pattern('Bb')
        self.assertTrue(bb_pattern[0], "Bb: Top-left hole should be covered")
        self.assertFalse(bb_pattern[1], "Bb: Top-right hole should be open")
        self.assertTrue(bb_pattern[2], "Bb: Bottom-left hole should be covered")
        self.assertFalse(bb_pattern[3], "Bb: Bottom-right hole should be open")
        
        # Test C: Bottom-left, bottom-right covered
        c_pattern = self.mapper.get_fingering_pattern('C')
        self.assertFalse(c_pattern[0], "C: Top-left hole should be open")
        self.assertFalse(c_pattern[1], "C: Top-right hole should be open")
        self.assertTrue(c_pattern[2], "C: Bottom-left hole should be covered")
        self.assertTrue(c_pattern[3], "C: Bottom-right hole should be covered")
        
        # Test D: Only bottom-left covered
        d_pattern = self.mapper.get_fingering_pattern('D')
        self.assertFalse(d_pattern[0], "D: Top-left hole should be open")
        self.assertFalse(d_pattern[1], "D: Top-right hole should be open")
        self.assertTrue(d_pattern[2], "D: Bottom-left hole should be covered")
        self.assertFalse(d_pattern[3], "D: Bottom-right hole should be open")
        
        # Test E: Only top-right covered
        e_pattern = self.mapper.get_fingering_pattern('E')
        self.assertFalse(e_pattern[0], "E: Top-left hole should be open")
        self.assertTrue(e_pattern[1], "E: Top-right hole should be covered")
        self.assertFalse(e_pattern[2], "E: Bottom-left hole should be open")
        self.assertFalse(e_pattern[3], "E: Bottom-right hole should be open")
    
    def test_pattern_validation_against_physical_constraints(self):
        """Test that patterns make sense from a physical playing perspective."""
        for note, pattern in self.reference_patterns.items():
            with self.subTest(note=note):
                # Verify pattern has exactly 4 elements (for 4-hole ocarina)
                self.assertEqual(len(pattern), 4, f"Pattern for {note} should have exactly 4 elements")
                
                # Verify all elements are boolean
                for i, hole_state in enumerate(pattern):
                    self.assertIsInstance(hole_state, bool, 
                                        f"Hole {i} state for {note} should be boolean")
                
                # Verify pattern is not all False (would be impossible to play distinctly)
                # Note: High F would be all False, but we're not testing that here
                if note != 'F_high':
                    hole_count = sum(pattern)
                    # Most notes should have at least one hole covered for distinct sound
                    # E is an exception with only top-right covered
                    if note == 'E':
                        self.assertEqual(hole_count, 1, f"{note} should have exactly 1 hole covered")
                    else:
                        self.assertGreaterEqual(hole_count, 1, f"{note} should have at least 1 hole covered")
    
    def test_supported_notes_completeness(self):
        """Test that all expected notes are supported."""
        supported_notes = self.mapper.get_supported_notes()
        expected_notes = set(self.reference_patterns.keys())
        
        self.assertEqual(supported_notes, expected_notes, 
                        "Supported notes should match reference pattern notes")
    
    def test_unsupported_notes_rejection(self):
        """Test that unsupported notes are properly rejected."""
        unsupported_notes = ['X', 'Y', 'Z', 'H', 'I', 'J', 'K', 'L', 'M', 'N']
        
        for note in unsupported_notes:
            with self.subTest(note=note):
                with self.assertRaises(ValueError) as context:
                    self.mapper.get_fingering_pattern(note)
                
                error_msg = str(context.exception)
                self.assertIn("Unsupported note", error_msg)
                self.assertIn(note, error_msg)
    
    def test_note_validation_functionality(self):
        """Test the note validation functionality."""
        # Test valid notes
        valid_notes = list(self.reference_patterns.keys())
        invalid_notes = self.mapper.validate_note_sequence(valid_notes)
        self.assertEqual(invalid_notes, [], "Valid notes should not be flagged as invalid")
        
        # Test invalid notes
        mixed_notes = ['F', 'G', 'X', 'A', 'Y', 'Bb']
        invalid_notes = self.mapper.validate_note_sequence(mixed_notes)
        self.assertEqual(set(invalid_notes), {'X', 'Y'}, "Should identify invalid notes correctly")
        
        # Test empty sequence
        invalid_notes = self.mapper.validate_note_sequence([])
        self.assertEqual(invalid_notes, [], "Empty sequence should be valid")
    
    def test_all_patterns_retrieval(self):
        """Test retrieval of all patterns at once."""
        all_patterns = self.mapper.get_all_patterns()
        
        # Verify all reference patterns are included
        for note, expected_pattern in self.reference_patterns.items():
            self.assertIn(note, all_patterns, f"Note {note} should be in all patterns")
            self.assertEqual(all_patterns[note], expected_pattern, 
                           f"Pattern for {note} should match reference in all patterns")
        
        # Verify no extra patterns are included
        self.assertEqual(set(all_patterns.keys()), set(self.reference_patterns.keys()),
                        "All patterns should contain exactly the reference notes")
    
    def test_fingering_pattern_objects(self):
        """Test FingeringPattern object creation and validation."""
        for note, holes in self.reference_patterns.items():
            with self.subTest(note=note):
                pattern = FingeringPattern(note=note, holes=holes)
                
                # Verify object properties
                self.assertEqual(pattern.note, note)
                self.assertEqual(pattern.holes, holes)
                
                # Test hole checking functionality
                for i, expected_state in enumerate(holes):
                    self.assertEqual(pattern.is_covered(i), expected_state,
                                   f"Hole {i} state should match for {note}")
    
    def test_pattern_documentation_consistency(self):
        """Test that patterns match the documented fingering chart."""
        # This test serves as documentation of the expected fingering patterns
        documented_patterns = {
            'F': "All holes covered (lowest note)",
            'G': "Top-left, bottom-left, bottom-right covered", 
            'A': "Top-left, top-right, bottom-left covered (3 holes)",
            'Bb': "Top-left, bottom-left covered (2 holes)",
            'C': "Bottom-left, bottom-right covered",
            'D': "Bottom-left only covered", 
            'E': "Top-right only covered"
        }
        
        for note, description in documented_patterns.items():
            with self.subTest(note=note, description=description):
                pattern = self.mapper.get_fingering_pattern(note)
                expected = self.reference_patterns[note]
                
                self.assertEqual(pattern, expected, 
                               f"Pattern for {note} ({description}) should match reference")


class TestFingeringPatternEdgeCases(unittest.TestCase):
    """Test edge cases and error conditions for fingering patterns."""
    
    def setUp(self):
        """Set up test fixtures."""
        self.mapper = FingeringMapper()
    
    def test_case_sensitivity(self):
        """Test that note names are case sensitive."""
        # Lowercase notes should not be supported
        lowercase_notes = ['f', 'g', 'a', 'bb', 'c', 'd', 'e']
        
        for note in lowercase_notes:
            with self.subTest(note=note):
                self.assertFalse(self.mapper.is_supported_note(note),
                               f"Lowercase note '{note}' should not be supported")
    
    def test_alternative_note_names(self):
        """Test handling of alternative note names."""
        # Test that 'Bb' is supported but 'A#' is not (for this implementation)
        self.assertTrue(self.mapper.is_supported_note('Bb'))
        self.assertFalse(self.mapper.is_supported_note('A#'))
        
        # Test that other enharmonic equivalents are not supported
        enharmonic_variants = ['A#', 'Db', 'C#', 'Eb', 'F#', 'Gb', 'Ab']
        for note in enharmonic_variants:
            with self.subTest(note=note):
                self.assertFalse(self.mapper.is_supported_note(note),
                               f"Enharmonic variant '{note}' should not be supported")
    
    def test_octave_specifications(self):
        """Test that octave specifications are not supported."""
        octave_notes = ['F4', 'G4', 'A4', 'Bb4', 'C5', 'D5', 'E5', 'F5']
        
        for note in octave_notes:
            with self.subTest(note=note):
                self.assertFalse(self.mapper.is_supported_note(note),
                               f"Octave-specified note '{note}' should not be supported")
    
    def test_whitespace_handling(self):
        """Test handling of notes with whitespace."""
        whitespace_notes = [' F', 'G ', ' A ', '\tBb', 'C\n']
        
        for note in whitespace_notes:
            with self.subTest(note=repr(note)):
                self.assertFalse(self.mapper.is_supported_note(note),
                               f"Note with whitespace {repr(note)} should not be supported")
    
    def test_empty_and_none_inputs(self):
        """Test handling of empty and None inputs."""
        # Empty string
        self.assertFalse(self.mapper.is_supported_note(''))
        
        # None input should return False (not supported)
        self.assertFalse(self.mapper.is_supported_note(None))
    
    def test_numeric_inputs(self):
        """Test handling of numeric inputs."""
        numeric_notes = ['1', '2', '3', '4', '5', '6', '7', '8']
        
        for note in numeric_notes:
            with self.subTest(note=note):
                self.assertFalse(self.mapper.is_supported_note(note),
                               f"Numeric note '{note}' should not be supported")


if __name__ == '__main__':
    unittest.main(verbosity=2)