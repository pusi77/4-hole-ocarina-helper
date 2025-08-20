"""
Ocarina Chart Generator

A Python application that converts text-based song notation into visual fingering diagrams
for 4-hole ocarinas.
"""

from .models import SongData, LayoutInfo, FingeringPattern
from .fingering_mapper import FingeringMapper
from .file_parser import FileParser, FileParsingError
from .chart_generator import ChartGenerator

__version__ = "1.0.0"
__author__ = "Ocarina Chart Generator"

__all__ = [
    'SongData',
    'LayoutInfo', 
    'FingeringPattern',
    'FingeringMapper',
    'FileParser',
    'FileParsingError',
    'ChartGenerator'
]