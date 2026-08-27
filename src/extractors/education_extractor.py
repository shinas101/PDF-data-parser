"""
Education section extraction engine.
Extracts degrees, institutions, fields of study, graduation dates, and GPAs using pattern matching.
"""

import re
from typing import List, Optional, Dict, Any, Tuple
from src.models import EducationEntry


class EducationExtractor:
    """Extracts structured education qualifications from resume text."""

    DEGREE_PATTERNS = [
        # Ph.D.
        (r"\b(?:ph\.?d\.?|doctor of philosophy|doctorate)\b", "Ph.D."),
        # Master's
        (r"\b(?:m\.?tech|master of technology)\b", "M.Tech"),
        (r"\b(?:m\.?s\.?|master of science)\b", "M.S."),
        (r"\b(?:m\.?e\.?|master of engineering)\b", "M.E."),
        (r"\b(?:m\.?b\.?a\.?|master of business administration)\b", "MBA"),
        (r"\b(?:m\.?c\.?a\.?|master of computer applications)\b", "MCA"),
        (r"\b(?:m\.?a\.?|master of arts)\b", "M.A."),
        (r"\b(?:m\.?sc\.?)\b", "M.Sc"),
        # Bachelor's
        (r"\b(?:b\.?tech|bachelor of technology)\b", "B.Tech"),
        (r"\b(?:b\.?e\.?|bachelor of engineering)\b", "B.E."),
        (r"(?<![a-zA-Z]\.)\b(?:b\.?s\.?|bachelor of science)\b(?!\s*college)", "B.S."),
        (r"\b(?:b\.?c\.?a\.?|bachelor of computer applications)\b", "BCA"),
        (r"\b(?:b\.?b\.?a\.?|bachelor of business administration)\b", "BBA"),
        (r"\b(?:b\.?a\.?|bachelor of arts)\b", "B.A."),
        (r"\b(?:b\.?sc\.?)\b", "B.Sc"),
        (r"\b(?:bachelor degree|undergraduate degree)\b", "Bachelor's Degree"),
        # Associate / Diploma / High School
        (r"\b(?:associate degree|associate of (?:science|arts|applied science))\b", "Associate Degree"),
        (r"\b(?:diploma in [a-zA-Z\s]+)\b", "Diploma"),
        (r"\b(?:higher\s*secondary(\s+education)?|12th\s*grade|class\s*xii|hss)\b", "Higher Secondary"),
        (r"\b(?:high\s*school(\s+education)?|secondary\s*school|10th\s*grade|class\s*x|sslc|cbse|icse|matriculation)\b", "High School"),
    ]

    INSTITUTION_KEYWORDS = [
        r"\b(?:l\.?b\.?s\.?\s+)?college\s+of\s+engineering(?:\s+[a-zA-Z\s]+)?",
        r"\b(?:university|college|institute|school|academy)\s+of\s+[a-zA-Z\s]+",
        r"\b[A-Za-z0-9\.\s&]+(?:university|institute of technology|institute|college|school of [a-zA-Z\s]+|academy|polytechnic|campus|hss|school)\b",
        r"\b(?:iit\s+[a-zA-Z]+|nit\s+[a-zA-Z]+|iiit\s+[a-zA-Z]+|bits pilani|mit|stanford university|stanford|harvard|oxford|cambridge|caltech|cmu|uc berkeley|ucla)\b"
    ]

    FIELD_PATTERNS = [
        r"(?:in|of|major in|specialization in)\s+([a-zA-Z\s&/]+(?:engineering|science|technology|mathematics|business|arts|economics|finance|physics|informatics|management))",
        r"\b(computer science(?:\s+and\s+engineering)?|electronics(?:\s+and\s+communication(?:\s+engineering)?)?|information technology|electrical engineering|mechanical engineering|data science|artificial intelligence|software engineering)\b"
    ]

    YEAR_RANGE_PATTERN = re.compile(
        r"\b((?:19|20)\d{2})\s*(?:-|–|to)\s*((?:19|20)\d{2}|present|expected\s*(?:19|20)\d{2})\b",
        re.IGNORECASE
    )
    SINGLE_YEAR_PATTERN = re.compile(r"\b((?:19|20)\d{2})\b")

    GPA_PATTERN = re.compile(
        r"\b(?:gpa|cgpa|score|percentage|grade)\s*[:\-]?\s*([0-9]+(?:\.[0-9]+)?(?:\s*/\s*[0-9]+(?:\.[0-9]+)?)?%?)",
        re.IGNORECASE
    )

    def extract(self, text: str, section_lines: Optional[List[str]] = None) -> List[EducationEntry]:
        """
        Extracts education entries from dedicated education section or full resume text.
        """
        lines_to_process = section_lines if (section_lines and len(section_lines) > 0) else text.splitlines()
        
        entries: List[EducationEntry] = []
        
        # Group lines into education chunks
        chunks = self._group_education_chunks(lines_to_process)

        for chunk in chunks:
            chunk_text = " ".join(chunk)
            degree = self._find_degree(chunk_text)
            institution = self._find_institution(chunk_text)
            start_yr, end_yr = self._find_years(chunk_text)
            field = self._find_field_of_study(chunk_text)
            gpa = self._find_gpa(chunk_text)

            # Avoid certification programs organized by colleges being treated as degrees
            if "training program" in chunk_text.lower() or "certificat" in chunk_text.lower():
                if not degree or degree in ["B.S.", "High School"]:
                    continue

            if degree or institution:
                entries.append(
                    EducationEntry(
                        degree=degree,
                        institution=institution,
                        field_of_study=field,
                        start_year=start_yr,
                        end_year=end_yr,
                        gpa_or_score=gpa,
                        raw_text=chunk_text.strip()
                    )
                )

        return entries

    def _group_education_chunks(self, lines: List[str]) -> List[List[str]]:
        """Groups consecutive lines representing an individual education block."""
        chunks: List[List[str]] = []
        current_chunk: List[str] = []

        for line in lines:
            line_str = line.strip()
            if not line_str:
                if current_chunk:
                    chunks.append(current_chunk)
                    current_chunk = []
                continue

            # Split if a new degree or education heading is encountered
            is_new_degree_line = bool(self._find_degree(line_str))
            has_date_range = bool(self.YEAR_RANGE_PATTERN.search(line_str))

            if current_chunk and (is_new_degree_line or has_date_range):
                cur_text = " ".join(current_chunk)
                if self._find_degree(cur_text) or self._find_institution(cur_text):
                    chunks.append(current_chunk)
                    current_chunk = []

            current_chunk.append(line_str)

        if current_chunk:
            chunks.append(current_chunk)

        return chunks

    def _find_degree(self, text: str) -> Optional[str]:
        for pattern, canonical_name in self.DEGREE_PATTERNS:
            if re.search(pattern, text, re.IGNORECASE):
                return canonical_name
        return None

    def _find_institution(self, text: str) -> Optional[str]:
        # Split by comma, pipe, dash to test substrings first
        segments = [s.strip() for s in re.split(r"[,|\-–\n]", text) if s.strip()]
        for seg in segments:
            for pat in self.INSTITUTION_KEYWORDS:
                match = re.search(pat, seg, re.IGNORECASE)
                if match:
                    inst = match.group(0).strip(" ,.-|")
                    inst = self._clean_institution_name(inst)
                    if len(inst) > 3 and not inst.lower().startswith("education"):
                        return inst.title() if not inst.isupper() else inst

        # Fallback to entire text search
        for pat in self.INSTITUTION_KEYWORDS:
            match = re.search(pat, text, re.IGNORECASE)
            if match:
                inst = match.group(0).strip(" ,.-|")
                inst = self._clean_institution_name(inst)
                if len(inst) > 3 and not inst.lower().startswith("education"):
                    return inst.title() if not inst.isupper() else inst
        return None

    def _clean_institution_name(self, inst: str) -> str:
        """Strips noise words, percentages, and trailing CGPA from institution string."""
        inst = re.sub(r"\b(?:cgpa|gpa|score|percentage|grade)\b.*$", "", inst, flags=re.IGNORECASE)
        inst = re.sub(r"\b\d+%\b", "", inst)
        inst = re.sub(r"\b(?:bachelor|master|degree|technology|engineering|in)\s+in\s+.*$", "", inst, flags=re.IGNORECASE)
        return inst.strip(" ,.-|:")

    def _find_years(self, text: str) -> Tuple[Optional[str], Optional[str]]:
        range_match = self.YEAR_RANGE_PATTERN.search(text)
        if range_match:
            return range_match.group(1), range_match.group(2).strip()

        single_matches = self.SINGLE_YEAR_PATTERN.findall(text)
        if len(single_matches) >= 2:
            return single_matches[0], single_matches[1]
        elif len(single_matches) == 1:
            return None, single_matches[0]

        return None, None

    def _find_field_of_study(self, text: str) -> Optional[str]:
        for pat in self.FIELD_PATTERNS:
            match = re.search(pat, text, re.IGNORECASE)
            if match:
                field = match.group(1).strip(" ,.-|")
                return field.title()
        return None

    def _find_gpa(self, text: str) -> Optional[str]:
        match = self.GPA_PATTERN.search(text)
        if match:
            return match.group(1).strip()
        return None
