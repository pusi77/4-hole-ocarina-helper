# Design Document

## Overview

The ocarina fingering chart generator is a Python application that converts text-based song notation into visual fingering diagrams. The system uses the Pillow (PIL) library for image generation and manipulation, providing a clean command-line interface for processing input files and generating PNG output images.

## Architecture

The application follows a modular architecture with clear separation of concerns:

```
┌─────────────────┐    ┌──────────────────┐    ┌─────────────────┐
│   File Parser   │───▶│  Chart Generator │───▶│  Image Renderer │
└─────────────────┘    └──────────────────┘    └─────────────────┘
         │                       │                       │
         ▼                       ▼                       ▼
┌─────────────────┐    ┌──────────────────┐    ┌─────────────────┐
│   Input Data    │    │ Fingering Mapper │    │   Output PNG    │
└─────────────────┘    └──────────────────┘    └─────────────────┘
```

### Core Components

1. **File Parser**: Handles input file reading and validation
2. **Fingering Mapper**: Maps note letters to hole patterns
3. **Chart Generator**: Orchestrates the chart creation process
4. **Image Renderer**: Creates and saves the visual output

## Components and Interfaces

### FileParser Class
```python
class FileParser:
    def parse_song_file(self, filepath: str) -> SongData
    def validate_notes(self, notes: List[str]) -> bool
```

**Responsibilities:**
- Read and parse input text files
- Extract song title from first line
- Parse note sequences from subsequent lines
- Validate note format and content

### FingeringMapper Class
```python
class FingeringMapper:
    def get_fingering_pattern(self, note: str) -> List[bool]
    def get_all_patterns(self) -> Dict[str, List[bool]]
```

**Responsibilities:**
- Store fingering patterns for each note
- Map note letters to 4-hole boolean patterns
- Provide pattern lookup functionality

### ChartGenerator Class
```python
class ChartGenerator:
    def generate_chart(self, song_data: SongData) -> Image
    def calculate_layout(self, song_data: SongData) -> LayoutInfo
```

**Responsibilities:**
- Orchestrate the chart generation process
- Calculate image dimensions and layout
- Coordinate between parsing and rendering

### ImageRenderer Class
```python
class ImageRenderer:
    def render_title(self, image: Image, title: str, position: Tuple[int, int])
    def render_note_row(self, image: Image, notes: List[str], y_position: int)
    def render_fingering_diagram(self, image: Image, pattern: List[bool], position: Tuple[int, int])
    def save_image(self, image: Image, filepath: str)
```

**Responsibilities:**
- Create PIL Image objects
- Draw fingering diagrams (circles and fills)
- Render text labels and titles
- Save final images to disk

## Data Models

### SongData
```python
@dataclass
class SongData:
    title: str
    note_lines: List[List[str]]
    
    def get_total_notes(self) -> int
    def get_max_line_length(self) -> int
```

### LayoutInfo
```python
@dataclass
class LayoutInfo:
    image_width: int
    image_height: int
    title_position: Tuple[int, int]
    note_spacing: int
    row_spacing: int
    diagram_size: int
```

### FingeringPattern
```python
@dataclass
class FingeringPattern:
    note: str
    holes: List[bool]  # [top_left, top_right, bottom_left, bottom_right]
    
    def is_covered(self, hole_index: int) -> bool
```

## Error Handling

### Input Validation
- **File Not Found**: Clear error message with file path
- **Empty File**: Guidance on expected format
- **Invalid Notes**: Specific error with note position and valid options
- **Malformed Input**: Detailed format requirements

### Processing Errors
- **Image Generation Failure**: Fallback error handling with system info
- **File Write Errors**: Permission and disk space error messages
- **Memory Issues**: Graceful handling of large song files

### Error Recovery
- Continue processing valid notes when encountering invalid ones
- Provide partial output when possible
- Log errors for debugging while maintaining user-friendly messages

## Testing Strategy

### Unit Tests
- **FileParser**: Test various input formats, edge cases, and error conditions
- **FingeringMapper**: Verify all note mappings match reference image
- **ImageRenderer**: Test circle drawing, text rendering, and layout calculations
- **ChartGenerator**: Test end-to-end chart generation with mock data

### Integration Tests
- **File Processing Pipeline**: Test complete flow from input file to output image
- **Error Handling**: Verify proper error propagation and user messaging
- **Output Validation**: Ensure generated images match expected format

### Test Data
- Sample song files with various note combinations
- Edge cases: single notes, long sequences, all possible notes
- Invalid input files for error testing
- Reference images for visual comparison

### Visual Testing
- Generate test charts and compare with reference fingering patterns
- Verify layout spacing and alignment
- Test different song lengths and title formats

## Implementation Notes

### Fingering Pattern Mapping
Based on the reference image, the hole patterns are:
- F: [True, True, True, True] (all covered)
- G: [True, False, True, True] 
- A: [True, False, True, False]
- Bb: [True, False, False, False]
- C: [False, False, True, True]
- D: [False, False, True, False]
- E: [False, True, False, False]
- F (high): [False, False, False, False] (all open)

### Image Specifications
- **Format**: PNG for crisp diagrams
- **Background**: White for printing compatibility
- **Circle Size**: 20px diameter for clear visibility
- **Spacing**: 60px between notes, 80px between rows
- **Font**: Arial or system default, 14pt for note labels, 18pt for title
- **Colors**: Black for filled holes, black outline for open holes

### Performance Considerations
- Efficient image memory management for large songs
- Lazy loading of fingering patterns
- Optimized drawing operations for batch processing