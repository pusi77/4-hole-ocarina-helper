"""
Performance tests for the Ocarina Chart Generator.

These tests verify that the application performs well with large song files
and handles resource usage efficiently.
"""

import time
import tempfile
import shutil
import unittest
import psutil
import os
from pathlib import Path
from unittest.mock import patch

from ocarina_chart_generator.chart_generator import ChartGenerator
from ocarina_chart_generator.models import SongData


class TestPerformance(unittest.TestCase):
    """Performance tests for chart generation."""
    
    def setUp(self):
        """Set up test fixtures."""
        self.generator = ChartGenerator()
        self.test_dir = tempfile.mkdtemp()
        self.test_songs_dir = Path(__file__).parent / "test_songs"
    
    def tearDown(self):
        """Clean up test fixtures."""
        shutil.rmtree(self.test_dir, ignore_errors=True)
    
    def test_single_note_performance(self):
        """Test performance with single note (baseline)."""
        song_data = SongData(
            title="Single Note Performance Test",
            note_lines=[["F"]]
        )
        
        start_time = time.time()
        layout = self.generator.calculate_layout(song_data)
        layout_time = time.time() - start_time
        
        # Layout calculation should be very fast
        self.assertLess(layout_time, 0.1, "Layout calculation should complete in under 0.1 seconds")
    
    def test_moderate_song_performance(self):
        """Test performance with moderate-sized song."""
        # Create a song with 10 rows of 8 notes each (80 total notes)
        note_lines = []
        notes = ["F", "G", "A", "Bb", "C", "D", "E", "F"]
        for i in range(10):
            note_lines.append(notes.copy())
        
        song_data = SongData(
            title="Moderate Performance Test",
            note_lines=note_lines
        )
        
        start_time = time.time()
        layout = self.generator.calculate_layout(song_data)
        layout_time = time.time() - start_time
        
        # Should still be fast for moderate size
        self.assertLess(layout_time, 0.5, "Moderate song layout should complete in under 0.5 seconds")
        
        # Verify layout is reasonable
        self.assertGreater(layout.image_width, 0)
        self.assertGreater(layout.image_height, 0)
    
    def test_large_song_file_performance(self):
        """Test performance with the large test song file."""
        large_song_file = self.test_songs_dir / "large_song.txt"
        if large_song_file.exists():
            start_time = time.time()
            
            try:
                chart_image = self.generator.generate_chart(str(large_song_file))
                generation_time = time.time() - start_time
                
                # Large song should complete within reasonable time
                self.assertLess(generation_time, 5.0, "Large song generation should complete in under 5 seconds")
                
                # Verify image was created successfully
                self.assertIsNotNone(chart_image)
                self.assertGreater(chart_image.size[0], 0)
                self.assertGreater(chart_image.size[1], 0)
                
            except Exception as e:
                self.fail(f"Large song generation failed: {str(e)}")
    
    def test_memory_usage_with_large_song(self):
        """Test memory usage doesn't grow excessively with large songs."""
        # Get initial memory usage
        process = psutil.Process(os.getpid())
        initial_memory = process.memory_info().rss / 1024 / 1024  # MB
        
        # Create a large song (50 rows of 8 notes each)
        note_lines = []
        notes = ["F", "G", "A", "Bb", "C", "D", "E", "F"]
        for i in range(50):
            note_lines.append(notes.copy())
        
        song_data = SongData(
            title="Memory Test Large Song",
            note_lines=note_lines
        )
        
        # Generate chart
        layout = self.generator.calculate_layout(song_data)
        
        # Check memory usage after generation
        final_memory = process.memory_info().rss / 1024 / 1024  # MB
        memory_increase = final_memory - initial_memory
        
        # Memory increase should be reasonable (less than 100MB for this test)
        self.assertLess(memory_increase, 100, 
                       f"Memory usage increased by {memory_increase:.1f}MB, which seems excessive")
    
    def test_layout_calculation_scaling(self):
        """Test that layout calculation time scales reasonably with song size."""
        sizes_and_times = []
        
        # Test different song sizes
        test_sizes = [1, 5, 10, 20, 50]
        
        for size in test_sizes:
            # Create song with 'size' rows of 8 notes each
            note_lines = []
            notes = ["F", "G", "A", "Bb", "C", "D", "E", "F"]
            for i in range(size):
                note_lines.append(notes.copy())
            
            song_data = SongData(
                title=f"Scaling Test {size} rows",
                note_lines=note_lines
            )
            
            # Time the layout calculation
            start_time = time.time()
            layout = self.generator.calculate_layout(song_data)
            calculation_time = time.time() - start_time
            
            sizes_and_times.append((size, calculation_time))
        
        # Verify that time doesn't grow exponentially
        # The largest test should not take more than 10x the smallest test
        smallest_time = sizes_and_times[0][1]
        largest_time = sizes_and_times[-1][1]
        
        time_ratio = largest_time / smallest_time if smallest_time > 0 else largest_time
        
        self.assertLess(time_ratio, 10.0, 
                       f"Layout calculation time ratio ({time_ratio:.1f}) suggests poor scaling")
    
    def test_concurrent_generation_performance(self):
        """Test performance when generating multiple charts concurrently."""
        import threading
        import queue
        
        # Create test song
        song_data = SongData(
            title="Concurrent Test",
            note_lines=[["F", "G", "A", "Bb", "C", "D", "E", "F"]]
        )
        
        results_queue = queue.Queue()
        errors_queue = queue.Queue()
        
        def generate_chart_worker():
            try:
                start_time = time.time()
                layout = self.generator.calculate_layout(song_data)
                generation_time = time.time() - start_time
                results_queue.put(generation_time)
            except Exception as e:
                errors_queue.put(str(e))
        
        # Start multiple threads
        num_threads = 5
        threads = []
        
        overall_start = time.time()
        
        for i in range(num_threads):
            thread = threading.Thread(target=generate_chart_worker)
            threads.append(thread)
            thread.start()
        
        # Wait for all threads to complete
        for thread in threads:
            thread.join()
        
        overall_time = time.time() - overall_start
        
        # Check for errors
        errors = []
        while not errors_queue.empty():
            errors.append(errors_queue.get())
        
        self.assertEqual(len(errors), 0, f"Concurrent generation had errors: {errors}")
        
        # Check that all threads completed
        results = []
        while not results_queue.empty():
            results.append(results_queue.get())
        
        self.assertEqual(len(results), num_threads, "Not all threads completed successfully")
        
        # Verify reasonable performance
        self.assertLess(overall_time, 2.0, "Concurrent generation should complete in under 2 seconds")
    
    def test_repeated_generation_performance(self):
        """Test performance when generating the same chart multiple times."""
        song_data = SongData(
            title="Repeated Generation Test",
            note_lines=[["F", "G", "A", "Bb"]]
        )
        
        times = []
        num_iterations = 10
        
        for i in range(num_iterations):
            start_time = time.time()
            layout = self.generator.calculate_layout(song_data)
            generation_time = time.time() - start_time
            times.append(generation_time)
        
        # Calculate statistics
        avg_time = sum(times) / len(times)
        max_time = max(times)
        min_time = min(times)
        
        # Verify consistent performance
        self.assertLess(avg_time, 0.1, "Average generation time should be under 0.1 seconds")
        self.assertLess(max_time, 0.5, "Maximum generation time should be under 0.5 seconds")
        
        # Verify times are relatively consistent (max shouldn't be much larger than min)
        if min_time > 0:
            time_variance = max_time / min_time
            self.assertLess(time_variance, 10.0, "Generation times should be relatively consistent")
    
    def test_edge_case_performance(self):
        """Test performance with edge cases."""
        edge_cases = [
            # Very wide song (single row with many notes)
            SongData("Wide Song", [["F"] * 30]),
            
            # Very tall song (many rows with single notes)
            SongData("Tall Song", [["F"] for _ in range(30)]),
            
            # Mixed layout (varying row lengths)
            SongData("Mixed Layout", [
                ["F"] * i for i in range(1, 11)
            ])
        ]
        
        for song_data in edge_cases:
            with self.subTest(title=song_data.title):
                start_time = time.time()
                
                try:
                    layout = self.generator.calculate_layout(song_data)
                    generation_time = time.time() - start_time
                    
                    # Edge cases should still complete in reasonable time
                    self.assertLess(generation_time, 1.0, 
                                   f"Edge case '{song_data.title}' took too long: {generation_time:.2f}s")
                    
                    # Verify layout is valid
                    self.assertGreater(layout.image_width, 0)
                    self.assertGreater(layout.image_height, 0)
                    
                except Exception as e:
                    self.fail(f"Edge case '{song_data.title}' failed: {str(e)}")
    
    def test_file_parsing_performance(self):
        """Test file parsing performance with large files."""
        # Create a large temporary file
        large_file = os.path.join(self.test_dir, "large_test.txt")
        
        with open(large_file, 'w') as f:
            f.write("Large Performance Test Song\n")
            # Write 100 lines of notes
            for i in range(100):
                f.write("F G A Bb C D E F\n")
        
        start_time = time.time()
        
        try:
            song_data = self.generator.file_parser.parse_song_file(large_file)
            parsing_time = time.time() - start_time
            
            # File parsing should be fast even for large files
            self.assertLess(parsing_time, 1.0, "Large file parsing should complete in under 1 second")
            
            # Verify parsed data
            self.assertEqual(song_data.title, "Large Performance Test Song")
            self.assertEqual(len(song_data.note_lines), 100)
            
        except Exception as e:
            self.fail(f"Large file parsing failed: {str(e)}")
    
    def test_memory_cleanup_after_generation(self):
        """Test that memory is properly cleaned up after chart generation."""
        process = psutil.Process(os.getpid())
        initial_memory = process.memory_info().rss / 1024 / 1024  # MB
        
        # Generate several charts
        for i in range(10):
            song_data = SongData(
                title=f"Cleanup Test {i}",
                note_lines=[["F", "G", "A", "Bb", "C", "D", "E", "F"]]
            )
            
            layout = self.generator.calculate_layout(song_data)
            # Explicitly delete to encourage garbage collection
            del layout
        
        # Force garbage collection
        import gc
        gc.collect()
        
        # Check memory usage after cleanup
        final_memory = process.memory_info().rss / 1024 / 1024  # MB
        memory_increase = final_memory - initial_memory
        
        # Memory should not have increased significantly
        self.assertLess(memory_increase, 50, 
                       f"Memory increased by {memory_increase:.1f}MB after cleanup, suggesting memory leaks")


class TestResourceLimits(unittest.TestCase):
    """Test resource limits and error handling for extreme cases."""
    
    def setUp(self):
        """Set up test fixtures."""
        self.generator = ChartGenerator()
    
    def test_maximum_song_size_limits(self):
        """Test that the application properly handles maximum size limits."""
        # Test maximum number of lines (should be rejected)
        try:
            large_note_lines = [["F"] for _ in range(101)]  # Over the 100 line limit
            song_data = SongData("Too Many Lines", large_note_lines)
            
            with self.assertRaises(ValueError) as context:
                self.generator.calculate_layout(song_data)
            
            self.assertIn("too many lines", str(context.exception).lower())
        except Exception as e:
            self.fail(f"Maximum lines test failed unexpectedly: {str(e)}")
    
    def test_maximum_notes_per_line_limits(self):
        """Test that the application properly handles maximum notes per line."""
        try:
            # Test maximum notes per line (should be rejected)
            long_line = ["F"] * 51  # Over the 50 note limit
            song_data = SongData("Too Many Notes Per Line", [long_line])
            
            with self.assertRaises(ValueError) as context:
                self.generator.calculate_layout(song_data)
            
            self.assertIn("too many notes", str(context.exception).lower())
        except Exception as e:
            self.fail(f"Maximum notes per line test failed unexpectedly: {str(e)}")
    
    def test_maximum_title_length_limits(self):
        """Test that the application properly handles maximum title length."""
        try:
            # Test maximum title length (should be rejected)
            long_title = "A" * 1001  # Over the 1000 character limit
            song_data = SongData(long_title, [["F"]])
            
            with self.assertRaises(ValueError) as context:
                self.generator.calculate_layout(song_data)
            
            self.assertIn("title is too long", str(context.exception).lower())
        except Exception as e:
            self.fail(f"Maximum title length test failed unexpectedly: {str(e)}")
    
    def test_reasonable_size_limits_acceptance(self):
        """Test that reasonable sizes within limits are accepted."""
        # Test sizes that should be accepted
        reasonable_cases = [
            # 50 lines (at limit)
            SongData("50 Lines", [["F"] for _ in range(50)]),
            
            # 50 notes per line (at limit)
            SongData("50 Notes Per Line", [["F"] * 50]),
            
            # 1000 character title (at limit)
            SongData("A" * 1000, [["F"]]),
        ]
        
        for song_data in reasonable_cases:
            with self.subTest(case=song_data.title[:20] + "..."):
                try:
                    layout = self.generator.calculate_layout(song_data)
                    self.assertIsNotNone(layout)
                    self.assertGreater(layout.image_width, 0)
                    self.assertGreater(layout.image_height, 0)
                except Exception as e:
                    self.fail(f"Reasonable size case failed: {str(e)}")


if __name__ == '__main__':
    # Only run performance tests if psutil is available
    try:
        import psutil
        unittest.main(verbosity=2)
    except ImportError:
        print("Skipping performance tests - psutil not available")
        print("Install psutil to run performance tests: pip install psutil")