# Implementation Plan

- [x] 1. Set up project structure and dependencies
  - Create main project directory with proper Python package structure
  - Set up requirements.txt with Pillow dependency
  - Create main entry point script
  - _Requirements: 4.4_

- [x] 2. Implement core data models
  - Create SongData dataclass with title and note_lines attributes
  - Create LayoutInfo dataclass for image layout calculations
  - Create FingeringPattern dataclass for note-to-hole mappings
  - Write unit tests for data model validation and methods
  - _Requirements: 1.1, 1.2_

- [x] 3. Implement fingering pattern mapping
  - Create FingeringMapper class with note-to-pattern dictionary
  - Implement get_fingering_pattern method for individual note lookup
  - Add validation for supported notes (F, G, A, Bb, C, D, E, F)
  - Write unit tests to verify all fingering patterns match reference image
  - _Requirements: 2.1, 2.2, 2.3, 2.4, 2.5, 2.6, 2.7, 2.8, 2.9_

- [x] 4. Implement file parsing functionality
  - Create FileParser class with parse_song_file method
  - Implement title extraction from first line of input file
  - Add note sequence parsing from subsequent lines
  - Implement input validation with specific error messages for invalid notes
  - Write unit tests for various input formats and error conditions
  - _Requirements: 1.1, 1.2, 1.3, 5.1, 5.2_

- [x] 5. Implement basic image rendering
  - Create ImageRenderer class with PIL Image initialization
  - Implement render_fingering_diagram method to draw circles for holes
  - Add logic for filled vs empty circles based on fingering patterns
  - Implement render_note_label method to display note letters below diagrams
  - Write unit tests for circle drawing and text rendering
  - _Requirements: 2.1, 3.4_

- [x] 6. Implement layout calculation system
  - Add calculate_layout method to ChartGenerator class
  - Implement dynamic image sizing based on song content
  - Calculate proper spacing between notes and rows
  - Add title positioning calculations
  - Write unit tests for layout calculations with various song sizes
  - _Requirements: 3.1, 3.2, 3.3_

- [x] 7. Implement title and row rendering
  - Add render_title method to ImageRenderer for song title display
  - Implement render_note_row method for horizontal note arrangement
  - Integrate title positioning with overall layout system
  - Add proper font sizing and text alignment
  - Write unit tests for title and row rendering functionality
  - _Requirements: 3.1, 3.2, 3.3_

- [x] 8. Implement chart generation orchestration
  - Create ChartGenerator class with generate_chart method
  - Integrate FileParser, FingeringMapper, and ImageRenderer components
  - Implement end-to-end chart generation from input file to image
  - Add error handling and propagation throughout the pipeline
  - Write integration tests for complete chart generation process
  - _Requirements: 1.1, 1.2, 2.1, 3.1, 3.2, 3.3, 3.4_

- [x] 9. Implement file output functionality
  - Add save_image method to ImageRenderer with PNG format
  - Implement filename generation using song title
  - Add file overwrite handling and unique naming for conflicts
  - Implement success confirmation and file path reporting
  - Write unit tests for file saving and naming logic
  - _Requirements: 4.1, 4.2, 4.3, 4.4_

- [x] 10. Implement comprehensive error handling
  - Add file existence validation with clear error messages
  - Implement malformed input detection and user guidance
  - Add graceful error handling for processing failures
  - Ensure application doesn't crash on invalid input
  - Write unit tests for all error conditions and recovery scenarios
  - _Requirements: 5.1, 5.2, 5.3, 5.4_

- [x] 11. Create command-line interface
  - Implement main CLI script with argument parsing
  - Add help text and usage instructions
  - Integrate all components into single executable workflow
  - Add verbose output options for debugging
  - Write integration tests for CLI functionality
  - _Requirements: 1.1, 4.4, 5.4_

- [x] 12. Add comprehensive testing and validation
  - Create test song files with various note combinations
  - Implement visual regression tests for generated images
  - Add performance tests for large song files
  - Create end-to-end tests with real ocarina song examples
  - Verify all fingering patterns match the reference image exactly
  - _Requirements: 1.1, 1.2, 1.3, 2.1, 2.2, 2.3, 2.4, 2.5, 2.6, 2.7, 2.8, 2.9, 3.1, 3.2, 3.3, 3.4, 4.1, 4.2, 4.3, 4.4, 5.1, 5.2, 5.3, 5.4_