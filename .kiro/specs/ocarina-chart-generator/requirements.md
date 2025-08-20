# Requirements Document

## Introduction

This feature creates a 4-hole ocarina fingering chart generator that converts text files containing song titles and note sequences into visual fingering diagrams. The application helps ocarina players learn new songs by showing the correct finger positions for each note in a clear, visual format.

## Requirements

### Requirement 1

**User Story:** As an ocarina player, I want to input a text file with a song title and note sequence, so that I can generate a visual fingering chart to help me learn the song.

#### Acceptance Criteria

1. WHEN a user provides a text file with the first line as title and subsequent lines as note sequences THEN the system SHALL parse the file and extract the title and notes
2. WHEN the input file contains note letters (F, G, A, Bb, C, D, E, F) THEN the system SHALL recognize each valid note
3. IF an invalid note is encountered THEN the system SHALL display an error message indicating the invalid note and its position

### Requirement 2

**User Story:** As an ocarina player, I want the generated image to show the correct fingering patterns for each note, so that I can see exactly which holes to cover.

#### Acceptance Criteria

1. WHEN generating fingering diagrams THEN the system SHALL display filled circles for covered holes and empty circles for open holes
2. WHEN displaying note F THEN the system SHALL show all four holes covered (top and bottom rows filled)
3. WHEN displaying note G THEN the system SHALL show top-left, top-middle, bottom-left, and bottom-middle holes covered
4. WHEN displaying note A THEN the system SHALL show top-left, top-middle, and bottom-left holes covered
5. WHEN displaying note Bb THEN the system SHALL show top-left and bottom-left holes covered
6. WHEN displaying note C THEN the system SHALL show bottom-left and bottom-middle holes covered
7. WHEN displaying note D THEN the system SHALL show bottom-left hole covered only
8. WHEN displaying note E THEN the system SHALL show top-right hole covered only
9. WHEN displaying note F (high) THEN the system SHALL show no holes covered (all open)

### Requirement 3

**User Story:** As an ocarina player, I want the output image to be clearly formatted with the song title and organized note layouts, so that I can easily read and follow the fingering chart.

#### Acceptance Criteria

1. WHEN generating the output image THEN the system SHALL display the song title at the top of the image
2. WHEN processing multiple lines of notes THEN the system SHALL create separate rows for each line in the input file
3. WHEN displaying notes in a row THEN the system SHALL arrange them horizontally with adequate spacing
4. WHEN showing fingering patterns THEN the system SHALL display the note letter below each fingering diagram
5. WHEN creating the image THEN the system SHALL use sufficient contrast and size for clear visibility

### Requirement 4

**User Story:** As an ocarina player, I want to save the generated fingering chart as an image file, so that I can reference it while practicing.

#### Acceptance Criteria

1. WHEN the fingering chart is generated THEN the system SHALL save it as a PNG image file
2. WHEN saving the image THEN the system SHALL use the song title as part of the filename
3. IF the output file already exists THEN the system SHALL either overwrite it or create a uniquely named version
4. WHEN the image is saved THEN the system SHALL confirm the successful creation and provide the file path

### Requirement 5

**User Story:** As a user, I want clear error handling and feedback, so that I can understand and fix any issues with my input files.

#### Acceptance Criteria

1. IF the input file does not exist THEN the system SHALL display a clear error message
2. IF the input file is empty or malformed THEN the system SHALL provide specific guidance on the expected format
3. WHEN the application encounters any processing error THEN the system SHALL display helpful error messages without crashing
4. WHEN the application completes successfully THEN the system SHALL provide confirmation of the generated output file