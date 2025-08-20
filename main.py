#!/usr/bin/env python3
"""
Main entry point for the Ocarina Chart Generator application.

This script provides a command-line interface for generating fingering charts
from text files containing song titles and note sequences.
"""

import sys
import argparse
import os
from pathlib import Path
from ocarina_chart_generator.chart_generator import ChartGenerator
from ocarina_chart_generator.file_parser import FileParsingError
from ocarina_chart_generator.image_renderer import ImageRenderer


class ApplicationError(Exception):
    """Base exception for application-level errors."""
    pass


class OutputError(ApplicationError):
    """Exception for output-related errors."""
    pass


def validate_input_file(filepath: str) -> None:
    """
    Validate that the input file exists and is readable.
    
    Args:
        filepath: Path to the input file
        
    Raises:
        ApplicationError: If file validation fails
    """
    input_path = Path(filepath)
    
    if not input_path.exists():
        raise ApplicationError(f"Input file '{filepath}' does not exist.")
    
    if not input_path.is_file():
        raise ApplicationError(f"'{filepath}' is not a file.")
    
    if not os.access(filepath, os.R_OK):
        raise ApplicationError(f"Input file '{filepath}' is not readable. Check file permissions.")
    
    # Check if file is empty
    if input_path.stat().st_size == 0:
        raise ApplicationError(
            f"Input file '{filepath}' is empty. "
            "Please provide a file with a song title on the first line "
            "and note sequences on subsequent lines."
        )


def validate_output_path(filepath: str) -> None:
    """
    Validate that the output path is writable.
    
    Args:
        filepath: Path where output will be written
        
    Raises:
        OutputError: If output path validation fails
    """
    output_path = Path(filepath)
    output_dir = output_path.parent
    
    # Check if output directory exists and is writable
    if not output_dir.exists():
        try:
            output_dir.mkdir(parents=True, exist_ok=True)
        except (OSError, PermissionError) as e:
            raise OutputError(
                f"Cannot create output directory '{output_dir}': {str(e)}. "
                "Check directory permissions."
            )
    
    if not os.access(output_dir, os.W_OK):
        raise OutputError(
            f"Output directory '{output_dir}' is not writable. "
            "Check directory permissions."
        )
    
    # Check if output file already exists and is writable
    if output_path.exists():
        if not os.access(filepath, os.W_OK):
            raise OutputError(
                f"Output file '{filepath}' exists but is not writable. "
                "Check file permissions or choose a different output path."
            )


def generate_chart_with_error_handling(input_file: str, output_file: str = None, verbose: bool = False) -> str:
    """
    Generate a chart with comprehensive error handling.
    
    Args:
        input_file: Path to input file
        output_file: Optional output file path
        verbose: Whether to enable verbose output
        
    Returns:
        Path to the generated chart file
        
    Raises:
        ApplicationError: For application-level errors
        OutputError: For output-related errors
    """
    try:
        if verbose:
            print(f"Initializing chart generator...")
        
        # Initialize chart generator
        generator = ChartGenerator()
        
        if verbose:
            print(f"Generating chart from '{input_file}'...")
        
        # Generate the chart image
        chart_image = generator.generate_chart(input_file)
        
        if verbose:
            print(f"Chart generated successfully. Image size: {chart_image.size}")
        
        # Determine output path
        if output_file:
            # Validate custom output path
            validate_output_path(output_file)
            output_path = output_file
        else:
            # Use automatic filename generation
            output_path = None
        
        # Save the chart
        if verbose:
            print(f"Saving chart image...")
        
        # Create image renderer for saving (we need layout info, so we'll parse again)
        song_data = generator.file_parser.parse_song_file(input_file)
        layout_info = generator.calculate_layout(song_data)
        image_renderer = ImageRenderer(layout_info)
        
        if output_path:
            saved_path = image_renderer.save_image(chart_image, filepath=output_path)
        else:
            saved_path = image_renderer.save_chart(chart_image, song_data.title)
        
        return saved_path
        
    except FileParsingError as e:
        # File parsing errors are already well-formatted
        raise ApplicationError(str(e))
    except ValueError as e:
        # Handle validation errors from chart generation
        error_msg = str(e)
        if "Song data must contain" in error_msg:
            raise ApplicationError(
                f"Invalid song data: {error_msg}. "
                "Please ensure your file has a title and at least one line of notes."
            )
        elif "Unsupported notes found" in error_msg:
            raise ApplicationError(
                f"Invalid notes in song: {error_msg}. "
                "Please check that all notes are valid ocarina notes (F, G, A, Bb, C, D, E)."
            )
        else:
            raise ApplicationError(f"Validation error: {error_msg}")
    except RuntimeError as e:
        # Handle chart generation runtime errors
        raise ApplicationError(f"Chart generation failed: {str(e)}")
    except IOError as e:
        # Handle file I/O errors during saving
        raise OutputError(f"Failed to save chart image: {str(e)}")
    except MemoryError:
        raise ApplicationError(
            "Insufficient memory to generate chart. "
            "Try reducing the song size or closing other applications."
        )
    except Exception as e:
        # Catch any unexpected errors to prevent crashes
        raise ApplicationError(
            f"An unexpected error occurred during chart generation: {str(e)}. "
            "Please check your input file format and try again."
        )


def main():
    """Main entry point for the application with comprehensive error handling."""
    parser = argparse.ArgumentParser(
        description="Generate ocarina fingering charts from text files",
        epilog="""
Example usage:
  %(prog)s song.txt                    # Generate chart with automatic filename
  %(prog)s song.txt -o chart.png       # Generate chart with custom filename
  %(prog)s song.txt -v                 # Generate chart with verbose output

Input file format:
  First line: Song title
  Subsequent lines: Space-separated notes (F, G, A, Bb, C, D, E)
  Note: 'B' is automatically converted to 'Bb' (4-hole ocarina doesn't have natural B)
  
Example input file:
  Mary Had a Little Lamb
  E D C D E E E
  D D D E G G
        """,
        formatter_class=argparse.RawDescriptionHelpFormatter
    )
    parser.add_argument(
        "input_file",
        help="Path to the input text file containing song title and notes"
    )
    parser.add_argument(
        "-o", "--output",
        help="Output file path (default: uses song title with .png extension)"
    )
    parser.add_argument(
        "-v", "--verbose",
        action="store_true",
        help="Enable verbose output for debugging"
    )
    
    # Parse arguments with error handling
    try:
        args = parser.parse_args()
    except SystemExit as e:
        # argparse calls sys.exit on error, we want to handle this gracefully
        if e.code != 0:
            print("\nFor help with usage, run: python main.py --help", file=sys.stderr)
        sys.exit(e.code)
    
    try:
        # Validate input file
        validate_input_file(args.input_file)
        
        if args.verbose:
            print(f"Input file validation passed: {args.input_file}")
        
        # Generate chart with comprehensive error handling
        output_path = generate_chart_with_error_handling(
            args.input_file, 
            args.output, 
            args.verbose
        )
        
        # Success message
        print(f"✓ Chart generated successfully: {output_path}")
        
        if args.verbose:
            # Provide additional information about the generated file
            file_size = os.path.getsize(output_path)
            print(f"  File size: {file_size:,} bytes")
            print(f"  Format: PNG")
        
    except ApplicationError as e:
        print(f"Error: {str(e)}", file=sys.stderr)
        if args.verbose:
            import traceback
            print("\nDetailed error information:", file=sys.stderr)
            traceback.print_exc()
        sys.exit(1)
    except OutputError as e:
        print(f"Output Error: {str(e)}", file=sys.stderr)
        if args.verbose:
            import traceback
            print("\nDetailed error information:", file=sys.stderr)
            traceback.print_exc()
        sys.exit(2)
    except KeyboardInterrupt:
        print("\nOperation cancelled by user.", file=sys.stderr)
        sys.exit(130)  # Standard exit code for SIGINT
    except Exception as e:
        # Final safety net to prevent crashes
        print(f"Unexpected error: {str(e)}", file=sys.stderr)
        print("This appears to be a bug. Please report this issue.", file=sys.stderr)
        if args.verbose:
            import traceback
            print("\nDetailed error information:", file=sys.stderr)
            traceback.print_exc()
        sys.exit(3)


if __name__ == "__main__":
    main()