"""
Section segmentation engine for resume text.
Identifies logical boundaries (Header, Summary, Experience, Education, Skills, Projects, etc.).
"""

import re
from typing import Dict, List, Tuple


class SectionSegmenter:
    """Segments raw resume text/lines into structured semantic sections."""

    SECTION_PATTERNS = {
        "header": [
            r"^contact\s*(information|info|details)?$",
            r"^personal\s*(information|details|profile)?$"
        ],
        "summary": [
            r"^(professional\s+)?summary$",
            r"^(career\s+)?objective$",
            r"^about\s*me$",
            r"^profile$",
            r"^executive\s+summary$",
            r"^overview$"
        ],
        "skills": [
            r"^(technical\s+|key\s+|core\s+|programming\s+)?skills(\s*(&|and)\s*(competencies|tools|technologies|proficiencies))?$",
            r"^core\s+competencies$",
            r"^technologies(\s*(&|and)\s*tools)?$",
            r"^tech\s+stack$",
            r"^skills\s*&\s*proficiencies$",
            r"^areas\s+of\s+expertise$"
        ],
        "experience": [
            r"^(work|professional|employment|industrial|practical)\s+(experience|history|background)$",
            r"^experience$",
            r"^work\s+history$",
            r"^employment\s+history$",
            r"^career\s+history$",
            r"^professional\s+background$",
            r"^internships?(\s*(&|and)\s*(certifications?|experience|work|training))?$",
            r"^work\s+experience\s*(&|and)?\s*internships?$"
        ],
        "education": [
            r"^education(\s*(&|and)\s*(qualifications|history|background))?$",
            r"^educational\s+background$",
            r"^academic\s+(background|qualifications|history|records?)$",
            r"^degrees(\s*(&|and)\s*education)?$",
            r"^qualifications?$"
        ],
        "projects": [
            r"^(software\s+|technical\s+|key\s+|academic\s+|personal\s+|major\s+|mini\s+)?projects?(\s*(&|and)\s*(contributions|work))?$",
            r"^open\s+source\s+contributions$"
        ],
        "certifications": [
            r"^certifications?(\s*(&|and)\s*(licenses|training|courses))?$",
            r"^courses\s*(&|and)\s*certifications?$",
            r"^training\s+programs?$",
            r"^credentials$"
        ],
        "awards": [
            r"^awards?(\s*(&|and)\s*honors?)?$",
            r"^achievements?$",
            r"^accomplishments?$"
        ],
        "publications": [
            r"^publications?$",
            r"^research\s+papers?$"
        ]
    }

    def segment(self, lines: List[str]) -> Dict[str, List[str]]:
        """
        Segments a list of text lines into categorized section blocks.
        
        Returns:
            Dict mapping section name (e.g. 'header', 'skills', 'experience', 'education')
            to list of lines belonging to that section.
        """
        sections: Dict[str, List[str]] = {
            "header": [],
            "summary": [],
            "skills": [],
            "experience": [],
            "education": [],
            "projects": [],
            "certifications": [],
            "awards": [],
            "other": []
        }

        current_section = "header"
        
        for line in lines:
            trimmed = line.strip()
            if not trimmed:
                continue

            detected_section = self._classify_heading(trimmed)
            if detected_section:
                current_section = detected_section
                continue

            if current_section in sections:
                sections[current_section].append(trimmed)
            else:
                sections["other"].append(trimmed)

        return sections

    def _classify_heading(self, line: str) -> str | None:
        """Determines if a given line is a section heading."""
        # Headings are usually short (under 40 chars, under 5 words)
        clean = line.strip(" :-\t•#|")
        if not clean or len(clean) > 40 or len(clean.split()) > 5:
            return None

        # Check for uppercase or title case emphasis
        for sec_name, patterns in self.SECTION_PATTERNS.items():
            for pat in patterns:
                if re.match(pat, clean, re.IGNORECASE):
                    return sec_name

        return None
