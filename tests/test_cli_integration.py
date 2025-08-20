#!/usr/bin/env python3
"""
Integration tests for the command-line interface of the Ocarina Chart Generator.

These tests verify the complete CLI functionality including argument parsing,
error handling, file processing, and output generation.
"""

import unittest
import sys
import os
import tempfile
import shutil
import subprocess
from pathlib import Path
from unittest.mock import patch, MagicMock
from io import StringIO

# Add the parent directory to the path to import main
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import main
from ocarina_chart_generator.file_parser import FileParsingError


class TestCLIIntegration(unittest.TestCase):
    """Integration tests for the complete CLI functionality."""
    
    def setUp(self):
        """Set up test fixtures with temporary directories and files."""
        # Create temporary directory for test files
        self.test_dir = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, self.test_dir)
        
        # Create sample input files
        self.valid_song_file = os.path.join(self.test_dir, "test_song.txt")
        with open(self.valid_song_file, 'w') as f:
            f.write("Mary Had a Little Lamb\n")
            f.write("E D C D E E E\n")
            f.write("D D D E G G\n")
        
        self.empty_file = os.path.join(self.test_dir, "empty.txt")
        with open(self.empty_file, 'w') as f:
            pass  # Create empty file
        
        self.invalid_notes_file = os.path.join(self.test_dir, "invalid_notes.txt")
        with open(self.invalid_notes_file, 'w') as f:
            f.write("Test Song\n")
            f.write("X Y Z\n")  # Invalid notes
        
        self.nonexistent_file = os.path.join(self.test_dir, "nonexistent.txt")
        
        # Output file paths
        self.output_file = os.path.join(self.test_dir, "output.png")
    
    def test_cli_help_display(self):
        """Test that help text is displayed correctly."""
        with patch('sys.argv', ['main.py', '--help']):
            with patch('sys.stdout', new_callable=StringIO) as mock_stdout:
                with self.assertRaises(SystemExit) as cm:
                    main.main()
                
                # Should exit with code 0 for help
                self.assertEqual(cm.exception.code, 0)
                
                # Check that help text contains expected elements
                help_output = mock_stdout.getvalue()
                self.assertIn("Generate ocarina fingering charts", help_output)
                self.assertIn("input_file", help_output)
                self.assertIn("--output", help_output)
                self.assertIn("--verbose", help_output)
                self.assertIn("Example usage:", help_output)
    
    def test_cli_missing_arguments(self):
        """Test CLI behavior when required arguments are missing."""
        with patch('sys.argv', ['main.py']):
            with patch('sys.stderr', new_callable=StringIO) as mock_stderr:
                with self.assertRaises(SystemExit) as cm:
                    main.main()
                
                # Should exit with non-zero code
                self.assertNotEqual(cm.exception.code, 0)
                
                # Should provide helpful error message
                error_output = mock_stderr.getvalue()
                self.assertIn("For help with usage", error_output)
    
    def test_cli_successful_chart_generation(self):
        """Test successful chart generation through CLI."""
        with patch('sys.argv', ['main.py', self.valid_song_file, '-o', self.output_file]):
            with patch('sys.stdout', new_callable=StringIO) as mock_stdout:
                # Should complete without raising exceptions
                main.main()
                
                # Check success message
                output = mock_stdout.getvalue()
                self.assertIn("Chart generated successfully", output)
                self.assertIn(self.output_file, output)
                
                # Verify output file was created
                self.assertTrue(os.path.exists(self.output_file))
                
                # Verify it's a valid PNG file (basic check)
                with open(self.output_file, 'rb') as f:
                    header = f.read(8)
                    self.assertEqual(header[:4], b'\x89PNG')  # PNG signature
    
    def test_cli_verbose_output(self):
        """Test verbose output functionality."""
        with patch('sys.argv', ['main.py', self.valid_song_file, '-o', self.output_file, '--verbose']):
            with patch('sys.stdout', new_callable=StringIO) as mock_stdout:
                main.main()
                
                output = mock_stdout.getvalue()
                
                # Check for verbose output messages
                self.assertIn("Input file validation passed", output)
                self.assertIn("Initializing chart generator", output)
                self.assertIn("Generating chart from", output)
                self.assertIn("Chart generated successfully", output)
                self.assertIn("File size:", output)
                self.assertIn("Format: PNG", output)
    
    def test_cli_automatic_filename_generation(self):
        """Test automatic filename generation when no output specified."""
        with patch('sys.argv', ['main.py', self.valid_song_file]):
            with patch('sys.stdout', new_callable=StringIO) as mock_stdout:
                main.main()
                
                output = mock_stdout.getvalue()
                self.assertIn("Chart generated successfully", output)
                
                # Should mention the generated filename (may have suffix for uniqueness)
                self.assertIn("Mary_Had_a_Little_Lamb", output)
                self.assertIn(".png", output)
    
    def test_cli_file_not_found_error(self):
        """Test CLI error handling for non-existent input files."""
        with patch('sys.argv', ['main.py', self.nonexistent_file]):
            with patch('sys.stderr', new_callable=StringIO) as mock_stderr:
                with self.assertRaises(SystemExit) as cm:
                    main.main()
                
                # Should exit with error code 1
                self.assertEqual(cm.exception.code, 1)
                
                error_output = mock_stderr.getvalue()
                self.assertIn("Error:", error_output)
                self.assertIn("does not exist", error_output)
    
    def test_cli_empty_file_error(self):
        """Test CLI error handling for empty input files."""
        with patch('sys.argv', ['main.py', self.empty_file]):
            with patch('sys.stderr', new_callable=StringIO) as mock_stderr:
                with self.assertRaises(SystemExit) as cm:
                    main.main()
                
                # Should exit with error code 1
                self.assertEqual(cm.exception.code, 1)
                
                error_output = mock_stderr.getvalue()
                self.assertIn("Error:", error_output)
                self.assertIn("empty", error_output)
    
    def test_cli_invalid_notes_error(self):
        """Test CLI error handling for files with invalid notes."""
        with patch('sys.argv', ['main.py', self.invalid_notes_file]):
            with patch('sys.stderr', new_callable=StringIO) as mock_stderr:
                with self.assertRaises(SystemExit) as cm:
                    main.main()
                
                # Should exit with error code 1
                self.assertEqual(cm.exception.code, 1)
                
                error_output = mock_stderr.getvalue()
                self.assertIn("Error:", error_output)
                self.assertIn("Invalid note", error_output)
    
    def test_cli_output_directory_creation(self):
        """Test that CLI creates output directories when needed."""
        nested_output = os.path.join(self.test_dir, "subdir", "nested", "output.png")
        
        with patch('sys.argv', ['main.py', self.valid_song_file, '-o', nested_output]):
            with patch('sys.stdout', new_callable=StringIO):
                main.main()
                
                # Verify nested directories were created
                self.assertTrue(os.path.exists(nested_output))
                self.assertTrue(os.path.isfile(nested_output))
    
    def test_cli_keyboard_interrupt_handling(self):
        """Test graceful handling of keyboard interrupts."""
        with patch('sys.argv', ['main.py', self.valid_song_file]):
            with patch('main.generate_chart_with_error_handling', side_effect=KeyboardInterrupt):
                with patch('sys.stderr', new_callable=StringIO) as mock_stderr:
                    with self.assertRaises(SystemExit) as cm:
                        main.main()
                    
                    # Should exit with code 130 (SIGINT)
                    self.assertEqual(cm.exception.code, 130)
                    
                    error_output = mock_stderr.getvalue()
                    self.assertIn("Operation cancelled by user", error_output)
    
    def test_cli_verbose_error_output(self):
        """Test that verbose mode provides detailed error information."""
        with patch('sys.argv', ['main.py', self.invalid_notes_file, '--verbose']):
            with patch('sys.stderr', new_callable=StringIO) as mock_stderr:
                with self.assertRaises(SystemExit):
                    main.main()
                
                error_output = mock_stderr.getvalue()
                self.assertIn("Detailed error information:", error_output)
    
    def test_validate_input_file_function(self):
        """Test the validate_input_file function directly."""
        # Test valid file
        main.validate_input_file(self.valid_song_file)  # Should not raise
        
        # Test non-existent file
        with self.assertRaises(main.ApplicationError) as cm:
            main.validate_input_file(self.nonexistent_file)
        self.assertIn("does not exist", str(cm.exception))
        
        # Test empty file
        with self.assertRaises(main.ApplicationError) as cm:
            main.validate_input_file(self.empty_file)
        self.assertIn("empty", str(cm.exception))
        
        # Test directory instead of file
        with self.assertRaises(main.ApplicationError) as cm:
            main.validate_input_file(self.test_dir)
        self.assertIn("not a file", str(cm.exception))
    
    def test_validate_output_path_function(self):
        """Test the validate_output_path function directly."""
        # Test valid output path
        main.validate_output_path(self.output_file)  # Should not raise
        
        # Test path that requires directory creation
        nested_path = os.path.join(self.test_dir, "new_dir", "output.png")
        main.validate_output_path(nested_path)  # Should create directory
        self.assertTrue(os.path.exists(os.path.dirname(nested_path)))
    
    def test_generate_chart_with_error_handling_function(self):
        """Test the generate_chart_with_error_handling function directly."""
        # Test successful generation
        result_path = main.generate_chart_with_error_handling(
            self.valid_song_file, 
            self.output_file, 
            verbose=False
        )
        self.assertEqual(result_path, self.output_file)
        self.assertTrue(os.path.exists(self.output_file))
        
        # Test with verbose output
        with patch('sys.stdout', new_callable=StringIO) as mock_stdout:
            main.generate_chart_with_error_handling(
                self.valid_song_file, 
                None,  # Auto-generate filename
                verbose=True
            )
            output = mock_stdout.getvalue()
            self.assertIn("Initializing chart generator", output)
            self.assertIn("Chart generated successfully", output)
        
        # Test error handling for invalid file
        with self.assertRaises(main.ApplicationError):
            main.generate_chart_with_error_handling(
                self.invalid_notes_file, 
                self.output_file, 
                verbose=False
            )


class TestCLISubprocess(unittest.TestCase):
    """Test CLI functionality by running as subprocess (more realistic testing)."""
    
    def setUp(self):
        """Set up test fixtures."""
        self.test_dir = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, self.test_dir)
        
        # Create a valid test song file
        self.song_file = os.path.join(self.test_dir, "test_song.txt")
        with open(self.song_file, 'w') as f:
            f.write("Test Song\n")
            f.write("C D E F\n")
        
        # Get path to main.py
        self.main_py = os.path.join(os.path.dirname(os.path.dirname(__file__)), "main.py")
    
    def test_subprocess_help(self):
        """Test help output via subprocess."""
        result = subprocess.run(
            [sys.executable, self.main_py, "--help"],
            capture_output=True,
            text=True
        )
        
        self.assertEqual(result.returncode, 0)
        self.assertIn("Generate ocarina fingering charts", result.stdout)
        self.assertIn("Example usage:", result.stdout)
    
    def test_subprocess_successful_generation(self):
        """Test successful chart generation via subprocess."""
        output_file = os.path.join(self.test_dir, "output.png")
        
        result = subprocess.run(
            [sys.executable, self.main_py, self.song_file, "-o", output_file],
            capture_output=True,
            text=True
        )
        
        self.assertEqual(result.returncode, 0)
        self.assertIn("Chart generated successfully", result.stdout)
        self.assertTrue(os.path.exists(output_file))
    
    def test_subprocess_verbose_output(self):
        """Test verbose output via subprocess."""
        result = subprocess.run(
            [sys.executable, self.main_py, self.song_file, "--verbose"],
            capture_output=True,
            text=True
        )
        
        self.assertEqual(result.returncode, 0)
        self.assertIn("Input file validation passed", result.stdout)
        self.assertIn("Initializing chart generator", result.stdout)
    
    def test_subprocess_file_not_found(self):
        """Test file not found error via subprocess."""
        nonexistent = os.path.join(self.test_dir, "nonexistent.txt")
        
        result = subprocess.run(
            [sys.executable, self.main_py, nonexistent],
            capture_output=True,
            text=True
        )
        
        self.assertEqual(result.returncode, 1)
        self.assertIn("does not exist", result.stderr)
    
    def test_subprocess_missing_arguments(self):
        """Test missing arguments error via subprocess."""
        result = subprocess.run(
            [sys.executable, self.main_py],
            capture_output=True,
            text=True
        )
        
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("For help with usage", result.stderr)


class TestCLIEdgeCases(unittest.TestCase):
    """Test edge cases and error conditions in CLI functionality."""
    
    def setUp(self):
        """Set up test fixtures."""
        self.test_dir = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, self.test_dir)
    
    def test_cli_with_special_characters_in_filename(self):
        """Test CLI with special characters in filenames."""
        # Create file with special characters in title
        special_file = os.path.join(self.test_dir, "special.txt")
        with open(special_file, 'w') as f:
            f.write("Song with Special Characters: !@#$%^&*()\n")
            f.write("C D E F\n")
        
        with patch('sys.argv', ['main.py', special_file]):
            with patch('sys.stdout', new_callable=StringIO) as mock_stdout:
                main.main()
                
                output = mock_stdout.getvalue()
                self.assertIn("Chart generated successfully", output)
    
    def test_cli_with_very_long_song_title(self):
        """Test CLI with very long song titles."""
        long_title_file = os.path.join(self.test_dir, "long_title.txt")
        long_title = "A" * 100  # 100 character title
        
        with open(long_title_file, 'w') as f:
            f.write(f"{long_title}\n")
            f.write("C D E F\n")
        
        with patch('sys.argv', ['main.py', long_title_file]):
            with patch('sys.stdout', new_callable=StringIO):
                main.main()  # Should complete successfully
    
    def test_cli_with_unicode_characters(self):
        """Test CLI with Unicode characters in song data."""
        unicode_file = os.path.join(self.test_dir, "unicode.txt")
        with open(unicode_file, 'w', encoding='utf-8') as f:
            f.write("Música Española 🎵\n")
            f.write("C D E F\n")
        
        with patch('sys.argv', ['main.py', unicode_file]):
            with patch('sys.stdout', new_callable=StringIO):
                main.main()  # Should complete successfully
    
    def test_cli_output_to_readonly_directory(self):
        """Test CLI error handling when output directory is read-only."""
        readonly_dir = os.path.join(self.test_dir, "readonly")
        os.makedirs(readonly_dir)
        
        # Make directory read-only (on Unix systems)
        if hasattr(os, 'chmod'):
            try:
                os.chmod(readonly_dir, 0o444)
                
                song_file = os.path.join(self.test_dir, "song.txt")
                with open(song_file, 'w') as f:
                    f.write("Test Song\n")
                    f.write("C D E F\n")
                
                output_file = os.path.join(readonly_dir, "output.png")
                
                with patch('sys.argv', ['main.py', song_file, '-o', output_file]):
                    with patch('sys.stderr', new_callable=StringIO) as mock_stderr:
                        with self.assertRaises(SystemExit) as cm:
                            main.main()
                        
                        # Should exit with error code (could be 1 or 2 depending on where error occurs)
                        self.assertIn(cm.exception.code, [1, 2])
                        
                        error_output = mock_stderr.getvalue()
                        self.assertIn("Error", error_output)  # Could be "Error:" or "Output Error:"
            
            finally:
                # Restore permissions for cleanup
                if os.path.exists(readonly_dir):
                    os.chmod(readonly_dir, 0o755)


if __name__ == '__main__':
    # Run tests with verbose output
    unittest.main(verbosity=2)