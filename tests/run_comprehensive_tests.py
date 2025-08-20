#!/usr/bin/env python3
"""
Comprehensive test runner for the Ocarina Chart Generator.

This script runs all comprehensive tests including visual regression,
performance, end-to-end, and fingering accuracy tests.
"""

import sys
import unittest
import os
import time
from pathlib import Path

# Add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent))

# Import all test modules
try:
    from tests.test_visual_regression import TestVisualRegression, TestImageQuality
    from tests.test_performance import TestPerformance, TestResourceLimits
    from tests.test_end_to_end import TestEndToEndWorkflow, TestCLIEndToEnd
    from tests.test_fingering_accuracy import TestFingeringAccuracy, TestFingeringPatternEdgeCases
    
    # Import existing test modules
    from tests.test_chart_generator import TestChartGenerator, TestChartGenerationIntegration
    from tests.test_cli_integration import TestCLIIntegration, TestCLISubprocess, TestCLIEdgeCases
    from tests.test_error_handling import TestMinimalErrorHandling
    from tests.test_file_parser import TestFileParser
    from tests.test_fingering_mapper import TestFingeringMapper
    from tests.test_image_renderer import TestImageRenderer
    from tests.test_models import TestSongData, TestLayoutInfo, TestFingeringPattern
    from tests.test_b_to_bb_conversion import TestBToBbConversion
    
    ALL_IMPORTS_SUCCESSFUL = True
except ImportError as e:
    print(f"Warning: Could not import all test modules: {e}")
    ALL_IMPORTS_SUCCESSFUL = False


class ComprehensiveTestResult(unittest.TextTestResult):
    """Custom test result class that provides detailed reporting."""
    
    def __init__(self, stream, descriptions, verbosity):
        super().__init__(stream, descriptions, verbosity)
        self.test_start_time = None
        self.suite_start_time = time.time()
        self.category_results = {}
        self.current_category = None
    
    def startTest(self, test):
        super().startTest(test)
        self.test_start_time = time.time()
    
    def stopTest(self, test):
        super().stopTest(test)
        if self.test_start_time:
            test_time = time.time() - self.test_start_time
            if self.current_category:
                if self.current_category not in self.category_results:
                    self.category_results[self.current_category] = {
                        'tests': 0, 'failures': 0, 'errors': 0, 'time': 0
                    }
                self.category_results[self.current_category]['tests'] += 1
                self.category_results[self.current_category]['time'] += test_time
    
    def addError(self, test, err):
        super().addError(test, err)
        if self.current_category:
            self.category_results[self.current_category]['errors'] += 1
    
    def addFailure(self, test, err):
        super().addFailure(test, err)
        if self.current_category:
            self.category_results[self.current_category]['failures'] += 1
    
    def print_summary(self):
        """Print a comprehensive summary of test results."""
        total_time = time.time() - self.suite_start_time
        
        print("\n" + "="*70)
        print("COMPREHENSIVE TEST SUMMARY")
        print("="*70)
        
        print(f"Total execution time: {total_time:.2f} seconds")
        print(f"Total tests run: {self.testsRun}")
        print(f"Failures: {len(self.failures)}")
        print(f"Errors: {len(self.errors)}")
        
        if self.category_results:
            print("\nResults by category:")
            print("-" * 50)
            for category, results in self.category_results.items():
                success_rate = ((results['tests'] - results['failures'] - results['errors']) / 
                              results['tests'] * 100) if results['tests'] > 0 else 0
                print(f"{category:25} | {results['tests']:3d} tests | "
                      f"{results['failures']:2d} failures | {results['errors']:2d} errors | "
                      f"{results['time']:6.2f}s | {success_rate:5.1f}% success")
        
        if self.failures:
            print(f"\nFAILURES ({len(self.failures)}):")
            print("-" * 50)
            for test, traceback in self.failures:
                print(f"FAIL: {test}")
                print(f"     {traceback.split('AssertionError:')[-1].strip()}")
        
        if self.errors:
            print(f"\nERRORS ({len(self.errors)}):")
            print("-" * 50)
            for test, traceback in self.errors:
                print(f"ERROR: {test}")
                error_line = traceback.split('\n')[-2] if '\n' in traceback else traceback
                print(f"      {error_line.strip()}")
        
        print("\n" + "="*70)


def create_test_suite():
    """Create a comprehensive test suite with all tests."""
    suite = unittest.TestSuite()
    
    if not ALL_IMPORTS_SUCCESSFUL:
        print("Skipping some tests due to import failures")
        return suite
    
    # Define test categories and their test classes
    test_categories = [
        ("Fingering Accuracy", [TestFingeringAccuracy, TestFingeringPatternEdgeCases]),
        ("Visual Regression", [TestVisualRegression, TestImageQuality]),
        ("Performance Tests", [TestPerformance, TestResourceLimits]),
        ("End-to-End Tests", [TestEndToEndWorkflow, TestCLIEndToEnd]),
        ("Core Functionality", [TestChartGenerator, TestChartGenerationIntegration]),
        ("CLI Integration", [TestCLIIntegration, TestCLISubprocess, TestCLIEdgeCases]),
        ("Error Handling", [TestMinimalErrorHandling]),
        ("Component Tests", [TestFileParser, TestFingeringMapper, TestImageRenderer]),
        ("Data Models", [TestSongData, TestLayoutInfo, TestFingeringPattern]),
        ("Note Conversion", [TestBToBbConversion])
    ]
    
    for category_name, test_classes in test_categories:
        print(f"Loading {category_name} tests...")
        for test_class in test_classes:
            try:
                category_suite = unittest.TestLoader().loadTestsFromTestCase(test_class)
                suite.addTest(category_suite)
            except Exception as e:
                print(f"  Warning: Could not load {test_class.__name__}: {e}")
    
    return suite


def run_specific_category(category_name):
    """Run tests for a specific category only."""
    category_map = {
        'fingering': [TestFingeringAccuracy, TestFingeringPatternEdgeCases],
        'visual': [TestVisualRegression, TestImageQuality],
        'performance': [TestPerformance, TestResourceLimits],
        'e2e': [TestEndToEndWorkflow, TestCLIEndToEnd],
        'core': [TestChartGenerator, TestChartGenerationIntegration],
        'cli': [TestCLIIntegration, TestCLISubprocess, TestCLIEdgeCases],
        'error': [TestMinimalErrorHandling],
        'components': [TestFileParser, TestFingeringMapper, TestImageRenderer],
        'models': [TestSongData, TestLayoutInfo, TestFingeringPattern]
    }
    
    if category_name not in category_map:
        print(f"Unknown category: {category_name}")
        print(f"Available categories: {', '.join(category_map.keys())}")
        return False
    
    suite = unittest.TestSuite()
    for test_class in category_map[category_name]:
        suite.addTest(unittest.TestLoader().loadTestsFromTestCase(test_class))
    
    runner = unittest.TextTestRunner(verbosity=2, resultclass=ComprehensiveTestResult)
    result = runner.run(suite)
    result.print_summary()
    
    return len(result.failures) == 0 and len(result.errors) == 0


def check_test_environment():
    """Check that the test environment is properly set up."""
    print("Checking test environment...")
    
    # Check for required directories
    test_songs_dir = Path(__file__).parent / "test_songs"
    if not test_songs_dir.exists():
        print(f"Warning: Test songs directory not found: {test_songs_dir}")
        return False
    
    # Check for test song files
    required_songs = [
        "simple_scale.txt",
        "mary_had_a_little_lamb.txt", 
        "single_note.txt",
        "all_notes_test.txt",
        "large_song.txt"
    ]
    
    missing_songs = []
    for song in required_songs:
        if not (test_songs_dir / song).exists():
            missing_songs.append(song)
    
    if missing_songs:
        print(f"Warning: Missing test song files: {missing_songs}")
        return False
    
    # Check for main application
    main_py = Path(__file__).parent.parent / "main.py"
    if not main_py.exists():
        print(f"Warning: Main application not found: {main_py}")
        return False
    
    print("Test environment check passed!")
    return True


def main():
    """Main entry point for comprehensive test runner."""
    import argparse
    
    parser = argparse.ArgumentParser(description="Run comprehensive tests for Ocarina Chart Generator")
    parser.add_argument("--category", "-c", 
                       help="Run tests for specific category only (fingering, visual, performance, e2e, core, cli, error, components, models)")
    parser.add_argument("--verbose", "-v", action="store_true",
                       help="Enable verbose output")
    parser.add_argument("--failfast", "-f", action="store_true", 
                       help="Stop on first failure")
    parser.add_argument("--skip-env-check", action="store_true",
                       help="Skip environment check")
    
    args = parser.parse_args()
    
    print("Ocarina Chart Generator - Comprehensive Test Suite")
    print("=" * 50)
    
    # Check environment unless skipped
    if not args.skip_env_check:
        if not check_test_environment():
            print("Environment check failed. Some tests may not work properly.")
            print("Use --skip-env-check to bypass this check.")
            response = input("Continue anyway? (y/N): ")
            if response.lower() != 'y':
                return 1
    
    # Run specific category if requested
    if args.category:
        print(f"\nRunning {args.category} tests only...")
        success = run_specific_category(args.category)
        return 0 if success else 1
    
    # Run all tests
    print("\nRunning all comprehensive tests...")
    suite = create_test_suite()
    
    if suite.countTestCases() == 0:
        print("No tests found to run!")
        return 1
    
    print(f"Found {suite.countTestCases()} tests to run\n")
    
    # Configure test runner
    verbosity = 2 if args.verbose else 1
    runner = unittest.TextTestRunner(
        verbosity=verbosity,
        failfast=args.failfast,
        resultclass=ComprehensiveTestResult
    )
    
    # Run tests
    result = runner.run(suite)
    
    # Print comprehensive summary
    result.print_summary()
    
    # Return appropriate exit code
    if len(result.failures) > 0 or len(result.errors) > 0:
        return 1
    else:
        print("\n🎉 All tests passed successfully!")
        return 0


if __name__ == "__main__":
    sys.exit(main())