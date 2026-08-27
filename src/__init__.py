"""
Resume Information Extraction System
"""

from src.parser import ResumeParser
from src.models import ResumeData, EducationEntry, ExperienceEntry, ContactInfo
from src import resumeparse

__version__ = "1.1.0"
__all__ = ["ResumeParser", "ResumeData", "EducationEntry", "ExperienceEntry", "ContactInfo", "resumeparse"]
