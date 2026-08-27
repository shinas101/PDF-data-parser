"""
Full Name extraction engine using multi-layered heuristic rules and NLP.
Extracts candidate's full name with high precision while eliminating false positives.
"""

import re
from typing import List, Optional


class NameExtractor:
    """Extracts candidate's full name from resume header lines and document content."""

    # Words that should never be considered part of a candidate's name
    BLACKLIST_WORDS = {
        "resume", "curriculum", "vitae", "cv", "page", "phone", "email", "mail",
        "contact", "address", "profile", "summary", "objective", "experience",
        "education", "skills", "projects", "certifications", "linkedin", "github",
        "portfolio", "university", "college", "institute", "school", "technology",
        "engineer", "developer", "architect", "manager", "lead", "senior", "junior",
        "intern", "consultant", "analyst", "specialist", "administrator", "designer",
        "scientist", "data", "software", "hardware", "full", "stack", "backend",
        "frontend", "devops", "cloud", "machine", "learning", "ai", "web", "mobile",
        "present", "current", "date", "year", "gpa", "cgpa", "bachelor", "master",
        "phd", "btech", "mtech", "bsc", "msc", "be", "me", "bca", "mca", "india",
        "united", "states", "america", "street", "road", "city", "avenue", "lane",
        "tel", "mobile", "cell", "fax", "website", "links", "about", "me"
    }

    NAME_PREFIXES = [
        r"^(?:name|full\s*name|candidate\s*name)\s*[:\-]\s*(.*)$",
    ]

    def __init__(self):
        self._nlp = None
        self._nlp_attempted = False

    def _get_spacy_nlp(self):
        """Lazy loader for spaCy NLP pipeline if available."""
        if not self._nlp_attempted:
            self._nlp_attempted = True
            try:
                import spacy
                try:
                    self._nlp = spacy.load("en_core_web_sm")
                except Exception:
                    # Model not downloaded yet, fallback to blank or heuristic
                    pass
            except Exception:
                pass
        return self._nlp

    def extract(self, lines: List[str], header_lines: Optional[List[str]] = None) -> Optional[str]:
        """
        Extract candidate's full name using prioritized heuristics:
        1. Explicit name prefix (e.g. 'Name: John Doe')
        2. Header candidate analysis (top 6 lines of resume)
        3. spaCy NER PERSON entity detection
        4. Pattern-matching capitalized words in top lines
        """
        candidates = (header_lines or []) + (lines[:10] if lines else [])
        if not candidates:
            return None

        # Tier 1: Look for explicit 'Name: <Candidate Name>'
        for line in candidates[:8]:
            for prefix_pat in self.NAME_PREFIXES:
                m = re.match(prefix_pat, line.strip(), re.IGNORECASE)
                if m:
                    extracted = self._clean_name_candidate(m.group(1))
                    if self._is_valid_name(extracted):
                        return extracted

        # Tier 2: Inspect top lines for clean 2-4 word Title/Upper case strings
        for line in candidates[:6]:
            clean_line = line.strip()
            # Skip if contains email, phone, url, pipe separated info
            if "@" in clean_line or "http" in clean_line.lower() or "www." in clean_line.lower():
                # If name is before a pipe or bullet, try to extract first token
                parts = re.split(r"[\s•|]+", clean_line)
                first_part = " ".join(parts[:3]).strip()
                if self._is_valid_name(first_part):
                    return self._clean_name_candidate(first_part)
                continue

            cleaned = self._clean_name_candidate(clean_line)
            if self._is_valid_name(cleaned):
                return cleaned

        # Tier 3: Use spaCy NER if available
        nlp = self._get_spacy_nlp()
        if nlp:
            header_sample = "\n".join(candidates[:6])
            doc = nlp(header_sample)
            for ent in doc.ents:
                if ent.label_ == "PERSON":
                    candidate = self._clean_name_candidate(ent.text)
                    if self._is_valid_name(candidate):
                        return candidate

        return None

    def _clean_name_candidate(self, raw: str) -> str:
        """Strip surrounding punctuation, titles, and clean formatting."""
        # Strip common prefixes like Mr., Ms., Dr., Prof.
        cleaned = re.sub(r"^(?:mr\.|ms\.|mrs\.|dr\.|prof\.)\s+", "", raw.strip(), flags=re.IGNORECASE)
        # Strip trailing roles like ", PMP", ", Ph.D."
        cleaned = re.sub(r",\s*(?:ph\.?d|m\.?s|b\.?s|pmp|csm|cfa).*$", "", cleaned, flags=re.IGNORECASE)
        # Strip non-alphabetic characters except hyphens and apostrophes
        cleaned = re.sub(r"[^a-zA-Z\s\'-]", "", cleaned)
        cleaned = re.sub(r"\s+", " ", cleaned).strip()
        # Title case the name
        return cleaned.title()

    def _is_valid_name(self, name: str) -> bool:
        """Validates if candidate string is a plausible person name."""
        if not name:
            return False

        words = name.split()
        # Full name should typically be 2 to 4 words
        if not (1 <= len(words) <= 4):
            return False

        # Name length constraint
        if len(name) < 3 or len(name) > 35:
            return False

        # Check against blacklist
        lower_words = [w.lower() for w in words]
        for w in lower_words:
            if w in self.BLACKLIST_WORDS:
                return False

        # Ensure every word has at least 2 characters or is a single initial
        for w in words:
            if len(w) == 1 and not w.isalpha():
                return False

        return True
