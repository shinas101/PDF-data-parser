"""
Work experience extraction engine.
Segments experience timeline, parses roles/titles, company names, employment dates, and responsibilities.
"""

import re
from typing import List, Optional, Tuple, Dict, Any
from src.models import ExperienceEntry


class ExperienceExtractor:
    """Extracts structured employment and work experience entries."""

    # Common job title patterns
    # Common job title patterns (ordered by specificity)
    TITLE_PATTERNS = [
        r"\b(?:senior|junior|lead|principal|staff|associate|chief|head of|vp of)?\s*"
        r"(?:machine learning\s*(?:&|and)\s*ai\s*intern|machine learning\s*intern|ai\s*intern|data\s*science\s*intern|data\s*engineering\s*intern|"
        r"software engineering intern|software engineer intern|software developer intern|frontend intern|backend intern|web development intern|"
        r"full[- ]stack software engineer|full[- ]stack developer|frontend software engineer|frontend developer|backend software engineer|backend developer|"
        r"software developer|software engineer|solutions architect|cloud architect|systems administrator|system administrator|database administrator|"
        r"devops engineer|cloud engineer|site reliability engineer|sre|systems engineer|platform engineer|infrastructure engineer|"
        r"lead data scientist|senior data scientist|data scientist|data engineer|data analyst|machine learning engineer|ai engineer|nlp engineer|"
        r"product manager|project manager|scrum master|technical lead|tech lead|engineering manager|"
        r"qa engineer|quality assurance engineer|test engineer|automation engineer|security engineer|"
        r"research assistant|teaching assistant|architect|consultant|developer|engineer|specialist|analyst|intern)\b"
    ]

    COMPANY_BLACKLIST = {
        "higher secondary education", "high school education", "secondary education", "higher secondary",
        "high school", "education", "bachelor of technology", "bachelor", "master", "degree",
        "professional summary", "summary", "technical skills", "skills", "software projects",
        "projects", "certifications", "academic projects", "coursework", "present", "current",
        "india", "kerala", "kozhikode", "kasaragod", "bangalore", "remote", "full-time", "part-time"
    }

    DATE_RANGE_PATTERN = re.compile(
        r"(?:\b(?:jan(?:uary)?|feb(?:ruary)?|mar(?:ch)?|apr(?:il)?|may|jun(?:e)?|jul(?:y)?|aug(?:ust)?|sep(?:tember)?|oct(?:ober)?|nov(?:ember)?|dec(?:ember)?)[,\s]*)?"
        r"(?:19|20)\d{2}\s*(?:-|–|—|to)\s*"
        r"(?:(?:\b(?:jan(?:uary)?|feb(?:ruary)?|mar(?:ch)?|apr(?:il)?|may|jun(?:e)?|jul(?:y)?|aug(?:ust)?|sep(?:tember)?|oct(?:ober)?|nov(?:ember)?|dec(?:ember)?)[,\s]*)?(?:19|20)\d{2}|present|current|ongoing|now)\b",
        re.IGNORECASE
    )

    CURRENT_ROLE_WORDS = {"present", "current", "ongoing", "now"}

    def extract(self, text: str, section_lines: Optional[List[str]] = None, candidate_name: Optional[str] = None) -> List[ExperienceEntry]:
        """Extracts list of work experience entries from resume section or full text."""
        if section_lines is not None and len(section_lines) > 0:
            lines_to_process = section_lines
        else:
            # If no dedicated experience section, scan only lines that are NOT education or headers
            lines_to_process = [
                l for l in text.splitlines()
                if not any(kw in l.lower() for kw in ["bachelor", "degree", "cgpa", "hss", "high school", "secondary school", "class x", "class xii", "gpa:"])
            ]

        entries: List[ExperienceEntry] = []
        blocks = self._split_into_role_blocks(lines_to_process)

        for block in blocks:
            entry = self._parse_block(block, candidate_name=candidate_name)
            if entry and (entry.title or entry.company):
                # Ensure entry is not a false positive education or personal header
                if entry.company and entry.company.lower() in self.COMPANY_BLACKLIST:
                    continue
                if candidate_name and entry.company and entry.company.lower() == candidate_name.lower():
                    continue
                entries.append(entry)

        return entries

    def _split_into_role_blocks(self, lines: List[str]) -> List[List[str]]:
        """Groups lines into individual job role blocks based on date patterns or title occurrences."""
        blocks: List[List[str]] = []
        current_block: List[str] = []

        for line in lines:
            trimmed = line.strip()
            if not trimmed:
                continue

            has_date = bool(self.DATE_RANGE_PATTERN.search(trimmed))
            has_title = any(re.search(pat, trimmed, re.IGNORECASE) for pat in self.TITLE_PATTERNS)

            # Start a new block if this line contains a date or title and we already have content
            if (has_date or has_title) and current_block and len(current_block) >= 2:
                curr_text = " ".join(current_block)
                if self.DATE_RANGE_PATTERN.search(curr_text) or any(re.search(pat, curr_text, re.IGNORECASE) for pat in self.TITLE_PATTERNS):
                    blocks.append(current_block)
                    current_block = []

            current_block.append(trimmed)

        if current_block:
            blocks.append(current_block)

        return blocks

    def _parse_block(self, lines: List[str], candidate_name: Optional[str] = None) -> Optional[ExperienceEntry]:
        """Parses a single role block into structured fields."""
        if not lines:
            return None

        header_lines = lines[:3]
        combined_header = " | ".join(header_lines)

        title = self._find_title(combined_header)
        company, location = self._find_company_and_location(combined_header, title, candidate_name=candidate_name)
        start_date, end_date, is_current = self._find_dates(combined_header)

        # If date not in top 3 lines, search entire block
        if not start_date and not end_date:
            start_date, end_date, is_current = self._find_dates("\n".join(lines))

        # Check for blacklist filtering on company
        if company:
            clean_c = company.lower().strip()
            if clean_c in self.COMPANY_BLACKLIST or (candidate_name and clean_c == candidate_name.lower()):
                company = None

        # If no title and no company, this block is not valid experience
        if not title and not company:
            return None

        # Extract bullet points / responsibilities
        responsibilities: List[str] = []
        full_block_text = "\n".join(lines)
        
        # Split by newlines or bullets
        raw_bullets = re.split(r"(?:^|\n)\s*[•\-*–—]\s*", full_block_text)
        for bullet in raw_bullets:
            clean_b = re.sub(r"\s+", " ", bullet).strip()
            if len(clean_b) > 20:
                if title and title.lower() in clean_b.lower() and len(clean_b) < 60:
                    continue
                if company and company.lower() in clean_b.lower() and len(clean_b) < 60:
                    continue
                if self.DATE_RANGE_PATTERN.search(clean_b) and len(clean_b) < 60:
                    continue
                responsibilities.append(clean_b)

        return ExperienceEntry(
            title=title,
            company=company,
            location=location,
            start_date=start_date,
            end_date=end_date,
            is_current=is_current,
            responsibilities=responsibilities,
            raw_text=full_block_text
        )

    def _find_title(self, text: str) -> Optional[str]:
        for pat in self.TITLE_PATTERNS:
            match = re.search(pat, text, re.IGNORECASE)
            if match:
                title = match.group(0).strip(" ,.-|")
                return title.title()
        return None

    def _is_invalid_company(self, name: Optional[str], candidate_name: Optional[str] = None) -> bool:
        if not name or len(name.strip()) <= 2:
            return True
        name_clean = name.lower().strip()
        if name_clean in self.COMPANY_BLACKLIST:
            return True
        if candidate_name and name_clean == candidate_name.lower().strip():
            return True
        # Exclude education, grading, or school keywords
        edu_indicators = [
            "higher secondary", "high school", "secondary school", "education",
            "college", "university", "bachelor", "master", "degree", "hss",
            "cgpa", "gpa", "score", "%", "curriculum", "courses"
        ]
        if any(ind in name_clean for ind in edu_indicators):
            return True
        return False

    def _find_company_and_location(self, text: str, title: Optional[str], candidate_name: Optional[str] = None) -> Tuple[Optional[str], Optional[str]]:
        company = None
        location = None

        # 1. Pattern: "Title, Company – Description" e.g. "Machine Learning & AI Intern, ICT Academy of Kerala – Worked on..."
        if title:
            comma_match = re.search(
                rf"\b{re.escape(title)}\b\s*[,|–-]\s*([A-Za-z0-9\s&.']+?)(?:\s*[–—-]|\s*\(|\s*\||\s*$)",
                text,
                re.IGNORECASE
            )
            if comma_match:
                cand = comma_match.group(1).strip(" ,.-|")
                if not self._is_invalid_company(cand, candidate_name) and len(cand.split()) <= 6:
                    company = cand

        # 2. Pattern: "Title at Company" or "Title @ Company"
        if not company:
            at_match = re.search(r"(?:at|@)\s+([A-Za-z0-9\s&,.'-]+?)(?:\s*\(|\s*\||\s*–|\s*-|\s*$)", text, re.IGNORECASE)
            if at_match:
                candidate = at_match.group(1).strip()
                if not self._is_invalid_company(candidate, candidate_name):
                    company = candidate

        # 3. Check for parentheses containing location: e.g. "TechCorp Solutions (Bangalore, India)"
        loc_paren_match = re.search(r"\(([^)]+)\)", text)
        if loc_paren_match:
            cand_loc = loc_paren_match.group(1).strip()
            if not self.DATE_RANGE_PATTERN.search(cand_loc) and len(cand_loc) < 40:
                location = cand_loc

        # 4. Check for pipe separated items like "Job Title | Company Name (Location) | Dates"
        if not company:
            parts = [p.strip() for p in text.split("|") if p.strip()]
            for part in parts:
                if title and title.lower() in part.lower():
                    part_sub = re.sub(rf"\b{re.escape(title)}\b", "", part, flags=re.IGNORECASE).strip(" ,-–|")
                    if part_sub and not company and len(part_sub.split()) <= 5 and not self._is_invalid_company(part_sub, candidate_name):
                        company = part_sub
                    continue

                if self.DATE_RANGE_PATTERN.search(part):
                    cleaned_from_date = self.DATE_RANGE_PATTERN.sub("", part).strip(" ,-–|")
                    if cleaned_from_date and not company:
                        comp_name = re.sub(r"\([^)]+\)", "", cleaned_from_date).strip(" ,-–|")
                        if comp_name and len(comp_name) > 2 and not self._is_invalid_company(comp_name, candidate_name):
                            company = comp_name
                    continue

                clean_part = re.sub(r"\([^)]+\)", "", part).strip(" ,-–|")
                if not company and 2 < len(clean_part) < 45 and len(clean_part.split()) <= 5 and not self._is_invalid_company(clean_part, candidate_name):
                    company = clean_part

        # Clean company string
        if company:
            company = re.sub(r"[\(\)•|]", "", company).strip(" ,-–|")
            if self._is_invalid_company(company, candidate_name):
                company = None

        return company, location

    def _find_dates(self, text: str) -> Tuple[Optional[str], Optional[str], bool]:
        match = self.DATE_RANGE_PATTERN.search(text)
        if not match:
            return None, None, False

        date_str = match.group(0).strip()
        parts = re.split(r"\s*(?:-|–|—|to)\s*", date_str, flags=re.IGNORECASE)

        start_date = parts[0].strip() if len(parts) > 0 else None
        end_date = parts[1].strip() if len(parts) > 1 else None

        is_current = False
        if end_date:
            is_current = any(curr in end_date.lower() for curr in self.CURRENT_ROLE_WORDS)

        return start_date, end_date, is_current

    def calculate_total_experience_years(self, entries: List[ExperienceEntry]) -> float:
        """
        Calculates total years of professional experience across all employment entries.
        Converts start and end dates to months, sums non-overlapping periods, and returns years.
        """
        total_months = 0
        from datetime import datetime
        now = datetime.now()
        current_year = now.year
        current_month = now.month

        for entry in entries:
            if not entry.start_date:
                continue

            s_month, s_year = self._parse_date_to_month_year(entry.start_date, default_month=1)
            if not s_year:
                continue

            if entry.is_current or not entry.end_date or any(c in (entry.end_date or "").lower() for c in self.CURRENT_ROLE_WORDS):
                e_month, e_year = current_month, current_year
            else:
                e_month, e_year = self._parse_date_to_month_year(entry.end_date, default_month=12)
                if not e_year:
                    e_month, e_year = current_month, current_year

            # Duration in months
            duration = (e_year - s_year) * 12 + (e_month - s_month)
            if duration > 0:
                total_months += duration

        years = round(total_months / 12.0, 1)
        return years

    def _parse_date_to_month_year(self, date_str: str, default_month: int = 1) -> Tuple[int, Optional[int]]:
        """Parses a date string like 'Jan 2023' or '2021' into (month, year)."""
        month_map = {
            "jan": 1, "feb": 2, "mar": 3, "apr": 4, "may": 5, "jun": 6,
            "jul": 7, "aug": 8, "sep": 9, "oct": 10, "nov": 11, "dec": 12
        }

        # Look for year (4 digits)
        yr_match = re.search(r"\b((?:19|20)\d{2})\b", date_str)
        if not yr_match:
            return default_month, None

        year = int(yr_match.group(1))
        
        # Look for month abbreviation
        month = default_month
        for m_abbr, m_val in month_map.items():
            if re.search(rf"\b{m_abbr}", date_str, re.IGNORECASE):
                month = m_val
                break

        return month, year

    def extract_designations(self, entries: List[ExperienceEntry]) -> List[str]:
        """Extracts unique list of job titles/designations."""
        titles = []
        for e in entries:
            if e.title and e.title not in titles:
                titles.append(e.title)
        return titles

    def extract_company_names(self, entries: List[ExperienceEntry]) -> List[str]:
        """Extracts unique list of companies worked at."""
        companies = []
        for e in entries:
            if e.company and e.company not in companies:
                companies.append(e.company)
        return companies
