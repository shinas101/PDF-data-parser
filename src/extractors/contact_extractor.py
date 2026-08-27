"""
Contact information extractor (Email, Phone, LinkedIn, GitHub, Portfolios).
Uses robust regular expressions, normalization algorithms, and boundary verification.
"""

import re
from typing import List, Optional, Tuple
from urllib.parse import urlparse
from src.models import ContactInfo


class ContactExtractor:
    """Extracts candidate contact details including email, phone, LinkedIn, GitHub, and portfolios."""

    # RFC 5322 compliant email regex pattern
    EMAIL_PATTERN = re.compile(
        r"[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+",
        re.IGNORECASE
    )

    # Multi-format phone regex (supports international +91, US formats, parentheses, dashes, spaces)
    PHONE_PATTERNS = [
        # +91 98765 43210 or +91-9876543210 or +1 (123) 456-7890
        re.compile(r"(?:\+?\d{1,3}[\s.-]?)?\(?\d{2,5}\)?[\s.-]?\d{3,5}[\s.-]?\d{3,5}"),
        # Indian 10-digit standard starting with 6,7,8,9
        re.compile(r"(?:\+91[\s-]?)?[6-9]\d{9}"),
    ]

    # LinkedIn URL / Handle patterns
    LINKEDIN_PATTERNS = [
        re.compile(r"(?:https?://)?(?:www\.)?linkedin\.com/in/([a-zA-Z0-9_-]+)/?", re.IGNORECASE),
        re.compile(r"(?:https?://)?(?:www\.)?linkedin\.com/pub/([a-zA-Z0-9_-]+)/?", re.IGNORECASE),
        re.compile(r"linkedin:\s*@?([a-zA-Z0-9_-]+)", re.IGNORECASE),
        re.compile(r"\bin/([a-zA-Z0-9_-]{3,})", re.IGNORECASE)
    ]

    # GitHub URL / Handle patterns
    GITHUB_PATTERNS = [
        re.compile(r"(?:https?://)?(?:www\.)?github\.com/([a-zA-Z0-9_-]+)/?", re.IGNORECASE),
        re.compile(r"github:\s*@?([a-zA-Z0-9_-]+)", re.IGNORECASE)
    ]

    # Generic URL pattern for personal portfolios/blogs
    URL_PATTERN = re.compile(
        r"https?://(?:www\.)?[-a-zA-Z0-9@:%._\+~#=]{1,256}\.[a-zA-Z0-9()]{1,6}\b(?:[-a-zA-Z0-9()@:%_\+.~#?&//=]*)",
        re.IGNORECASE
    )

    # Blacklist domains for portfolio extraction
    EXCLUDED_DOMAINS = {
        "linkedin.com", "github.com", "google.com", "facebook.com", "twitter.com",
        "x.com", "instagram.com", "medium.com", "youtube.com", "t.me", "wa.me"
    }

    def extract(self, text: str, lines: Optional[List[str]] = None) -> ContactInfo:
        """Extract all contact information from full text and lines."""
        email = self.extract_email(text)
        phone = self.extract_phone(text)
        linkedin = self.extract_linkedin(text)
        github = self.extract_github(text)
        portfolios = self.extract_portfolios(text)

        return ContactInfo(
            email=email,
            phone=phone,
            linkedin=linkedin,
            github=github,
            portfolio_urls=portfolios
        )

    def extract_email(self, text: str) -> Optional[str]:
        """Extracts and normalizes the primary candidate email."""
        # Find all candidates
        matches = self.EMAIL_PATTERN.findall(text)
        if not matches:
            return None
        
        # Filter out common invalid false positives (e.g. image filenames, placeholder examples)
        for match in matches:
            cleaned = match.strip(".,;:<>\"'()")
            lower = cleaned.lower()
            if any(ext in lower for ext in [".png", ".jpg", ".jpeg", ".gif", "example.com", "yoursite.com"]):
                continue
            return cleaned

        return matches[0].strip(".,;:<>\"'()")

    def extract_phone(self, text: str) -> Optional[str]:
        """
        Extracts and standardizes the phone number.
        Validates digit count (typically 10 to 13 digits) to eliminate false positives like dates or postal codes.
        """
        # Look in top 30 lines first as phone is always in header
        candidate_lines = text.splitlines()[:30]
        header_text = "\n".join(candidate_lines)

        for pat in self.PHONE_PATTERNS:
            for match in pat.finditer(header_text):
                raw_phone = match.group(0).strip()
                # Count digits
                digits = re.sub(r"\D", "", raw_phone)
                # Valid phone numbers usually have 10-13 digits
                if 10 <= len(digits) <= 13:
                    # Avoid date ranges like 2019-2023 or years like 20202021
                    if len(digits) == 10 and digits.startswith("20") and ("201" in digits or "202" in digits):
                        continue
                    return self._format_phone(raw_phone)

        # Fallback to full text if header scan yielded nothing
        for pat in self.PHONE_PATTERNS:
            for match in pat.finditer(text):
                raw_phone = match.group(0).strip()
                digits = re.sub(r"\D", "", raw_phone)
                if 10 <= len(digits) <= 13:
                    return self._format_phone(raw_phone)

        return None

    def _format_phone(self, phone_str: str) -> str:
        """Standardizes phone number format for clean readability."""
        cleaned = re.sub(r"[^\d+]", " ", phone_str)
        cleaned = re.sub(r"\s+", " ", cleaned).strip()
        return cleaned

    def extract_linkedin(self, text: str) -> Optional[str]:
        """Extracts LinkedIn profile URL or username."""
        for pat in self.LINKEDIN_PATTERNS:
            match = pat.search(text)
            if match:
                identifier = match.group(1).strip()
                # Return normalized URL
                return f"https://linkedin.com/in/{identifier}"
        return None

    def extract_github(self, text: str) -> Optional[str]:
        """Extracts GitHub profile URL or username."""
        for pat in self.GITHUB_PATTERNS:
            match = pat.search(text)
            if match:
                identifier = match.group(1).strip()
                if identifier.lower() in ["com", "pages", "blob", "features", "pricing"]:
                    continue
                return f"https://github.com/{identifier}"
        return None

    def extract_portfolios(self, text: str) -> List[str]:
        """Extracts personal website / portfolio URLs, excluding standard corporate/social domains."""
        urls = self.URL_PATTERN.findall(text)
        portfolios = []
        for url in urls:
            parsed = urlparse(url)
            domain = parsed.netloc.lower()
            # Check exclusions
            if any(excluded in domain for excluded in self.EXCLUDED_DOMAINS):
                continue
            if url not in portfolios:
                portfolios.append(url)
        return portfolios
