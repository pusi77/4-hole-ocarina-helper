Disclaimer: everything was vibe-coded with Kiro

# Ocarina Chart Generator

A Python application that converts text-based song notation into visual fingering diagrams for 4-hole ocarinas.

## Installation

1. Install dependencies:
```bash
pip install -r requirements.txt
```

2. Run the application:
```bash
python main.py <input_file>
```

## Usage

Create a text file with the song title on the first line and note sequences on subsequent lines:

```
Twinkle Twinkle Little Star
C C G G A A G
F F E E D D C
```

You can also use 'B' which will be automatically converted to 'Bb':

```
The Legend of Zelda - Song of Time
A D F
A D F
A C B G
F G A
D C E D
```

Then generate the fingering chart:

```bash
python main.py song.txt
```

## Project Structure

```
ocarina-chart-generator/
├── ocarina_chart_generator/    # Main package directory
│   └── __init__.py            # Package initialization
├── main.py                    # Main entry point script
├── requirements.txt           # Python dependencies
├── setup.py                  # Package setup configuration
└── README.md                 # Project documentation
```

## Supported Notes

The generator supports the following notes for 4-hole ocarinas:
- F, G, A, Bb, C, D, E, F (high)

**Note**: The letter 'B' is automatically converted to 'Bb' since 4-hole ocarinas don't have a natural B note. This makes it easier to input songs that use standard musical notation.