"""
Base abstract document loader.
"""

from abc import ABC, abstractmethod
from typing import Dict, Any, List, Optional
from pathlib import Path


class DocumentContent:
    """Container for extracted document text, metadata, and layout blocks."""
    def __init__(self, raw_text: str, lines: List[str], metadata: Optional[Dict[str, Any]] = None):
        self.raw_text = raw_text
        self.lines = lines
        self.metadata = metadata or {}

    def __str__(self) -> str:
        return self.raw_text


class BaseLoader(ABC):
    """Abstract interface for all document format loaders."""
    
    @abstractmethod
    def load(self, file_path: Path) -> DocumentContent:
        """
        Load and parse the document file from disk.
        
        Args:
            file_path: Path to the target document.
            
        Returns:
            DocumentContent containing raw text, line list, and document metadata.
        """
        pass
