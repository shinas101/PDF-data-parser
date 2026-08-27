"""
Skills extraction engine using ontology-based phrase matching and taxonomy categorization.
Handles multi-word skills, special symbol skills (C++, C#, .NET, Node.js), and domain classification.
"""

import json
import re
from pathlib import Path
from typing import Dict, List, Set, Tuple


class SkillsExtractor:
    """Extracts and categorizes skills from resume text using gazetteer and boundary-aware regex matching."""

    DEFAULT_SKILLS_PATH = Path(__file__).parent.parent / "data" / "skills_database.json"

    def __init__(self, skills_db_path: Path = DEFAULT_SKILLS_PATH):
        self.skills_db_path = skills_db_path
        self.taxonomy = self._load_taxonomy()
        self._compiled_patterns = self._build_patterns()

    def _load_taxonomy(self) -> Dict[str, List[str]]:
        """Loads categorized skills from JSON."""
        if not self.skills_db_path.exists():
            return {}
        with open(self.skills_db_path, "r", encoding="utf-8") as f:
            return json.load(f)

    def _build_patterns(self) -> List[Tuple[str, str, re.Pattern]]:
        """
        Precompiles regex patterns for all skills in the taxonomy.
        Ensures special characters (C++, C#, .NET, etc.) are matched safely with correct word boundaries.
        Returns:
            List of (canonical_skill_name, category, compiled_regex)
        """
        compiled = []
        for category, skill_list in self.taxonomy.items():
            for skill in skill_list:
                escaped = re.escape(skill)
                # If skill ends or begins with non-word character (like C++, C#, .NET), custom boundary
                pattern_str = rf"(?<![a-zA-Z0-9]){escaped}(?![a-zA-Z0-9])"
                compiled_pat = re.compile(pattern_str, re.IGNORECASE)
                compiled.append((skill, category, compiled_pat))
        
        # Sort so longer phrases match first (e.g. 'React Native' before 'React')
        compiled.sort(key=lambda item: len(item[0]), reverse=True)
        return compiled

    def extract(self, text: str, section_dict: Dict[str, List[str]] = None) -> Tuple[List[str], Dict[str, List[str]]]:
        """
        Extracts all skills from the text and categorizes them.
        
        Returns:
            Tuple of:
            - list of unique canonical skill names in order of appearance / relevance
            - dict of category -> list of matched canonical skills
        """
        found_skills: Set[str] = set()
        categorized: Dict[str, List[str]] = {cat: [] for cat in self.taxonomy.keys()}

        # 1. First scan dedicated skills section with high weight
        skills_text = ""
        if section_dict and "skills" in section_dict and section_dict["skills"]:
            skills_text = " \n ".join(section_dict["skills"])

        full_search_corpus = f"{skills_text}\n\n{text}"

        for canonical_name, category, pat in self._compiled_patterns:
            if pat.search(full_search_corpus):
                if canonical_name not in found_skills:
                    found_skills.add(canonical_name)
                    categorized[category].append(canonical_name)

        # Clean empty categories
        cleaned_categorized = {k: v for k, v in categorized.items() if v}

        # Return sorted list for stable output
        skills_list = list(found_skills)
        skills_list.sort(key=lambda s: s.lower())

        return skills_list, cleaned_categorized
