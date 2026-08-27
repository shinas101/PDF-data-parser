"""
Convenience high-level file reader API.
Provides quick one-line resume reading and structured dictionary extraction.
"""

from pathlib import Path
from typing import Dict, Any, Union
from src.parser import ResumeParser

# Global parser instance for fast repeated calls
_parser = ResumeParser()


def read_file(file_path: Union[str, Path]) -> Dict[str, Any]:
    """
    Parses resume file and returns a clean, structured summary dictionary:
    {
        "name": str,
        "email": str,
        "phone": str,
        "total_exp": float,
        "university": list[str],
        "designition": list[str],
        "degree": list[str],
        "skills": list[str],
        "Companies worked at": list[str]
    }
    """
    data = _parser.parse(file_path)
    return data.to_summary_dict()
