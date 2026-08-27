"""
Unit tests for individual extractor components:
- ContactExtractor (Email, Phone, LinkedIn, GitHub, Portfolios)
- NameExtractor
- SkillsExtractor
- EducationExtractor
- ExperienceExtractor
- SectionSegmenter
"""

import pytest
from src.extractors import (
    ContactExtractor,
    NameExtractor,
    SkillsExtractor,
    EducationExtractor,
    ExperienceExtractor,
    SectionSegmenter
)


class TestContactExtractor:
    @pytest.fixture
    def extractor(self):
        return ContactExtractor()

    def test_email_extraction(self, extractor):
        text = "Contact me at john.doe@techcompany.org or support@example.com for inquiries."
        email = extractor.extract_email(text)
        assert email == "john.doe@techcompany.org"

    def test_phone_extraction_indian(self, extractor):
        text = "Name: Rahul Verma\nPhone: +91 9876543210\nLocation: Bangalore"
        phone = extractor.extract_phone(text)
        assert phone is not None
        assert "9876543210" in phone.replace(" ", "")

    def test_phone_extraction_us(self, extractor):
        text = "Jane Smith\n(555) 123-4567 | jane@domain.com\nSan Francisco, CA"
        phone = extractor.extract_phone(text)
        assert phone is not None
        assert "555" in phone and "123" in phone and "4567" in phone

    def test_phone_extraction_international(self, extractor):
        text = "David Miller\n+44 7911 123456\nLondon, UK"
        phone = extractor.extract_phone(text)
        assert phone is not None
        assert "7911" in phone and "123456" in phone

    def test_linkedin_extraction(self, extractor):
        text1 = "Profile: https://www.linkedin.com/in/alex-dev-2024/"
        text2 = "linkedin.com/in/sarah-connor"
        text3 = "LinkedIn: @john_doe"

        assert extractor.extract_linkedin(text1) == "https://linkedin.com/in/alex-dev-2024"
        assert extractor.extract_linkedin(text2) == "https://linkedin.com/in/sarah-connor"
        assert extractor.extract_linkedin(text3) == "https://linkedin.com/in/john_doe"

    def test_github_extraction(self, extractor):
        text1 = "Code portfolio: https://github.com/developer123"
        text2 = "github.com/octocat"
        assert extractor.extract_github(text1) == "https://github.com/developer123"
        assert extractor.extract_github(text2) == "https://github.com/octocat"


class TestNameExtractor:
    @pytest.fixture
    def extractor(self):
        return NameExtractor()

    def test_name_with_prefix(self, extractor):
        lines = ["Full Name: Alexander Wright", "Email: alex@example.com"]
        name = extractor.extract(lines)
        assert name == "Alexander Wright"

    def test_name_in_header_top_line(self, extractor):
        lines = [
            "Priya Patel",
            "Software Development Engineer",
            "priya@domain.com | +91 9123456789",
            "Bangalore, India"
        ]
        name = extractor.extract(lines)
        assert name == "Priya Patel"

    def test_name_ignores_blacklist(self, extractor):
        lines = [
            "CURRICULUM VITAE",
            "SENIOR SOFTWARE ENGINEER",
            "Michael Chang",
            "michael@chang.io"
        ]
        name = extractor.extract(lines)
        assert name == "Michael Chang"


class TestSkillsExtractor:
    @pytest.fixture
    def extractor(self):
        return SkillsExtractor()

    def test_special_symbol_skills(self, extractor):
        text = "Proficient in C++, C#, .NET Core, Node.js, and CI/CD pipelines."
        skills, cat = extractor.extract(text)
        assert "C++" in skills
        assert "C#" in skills
        assert ".NET Core" in skills or ".NET" in skills
        assert "Node.js" in skills
        assert "CI/CD" in skills

    def test_multi_word_skills(self, extractor):
        text = "Experience with Machine Learning, Deep Learning, Natural Language Processing, and PostgreSQL."
        skills, cat = extractor.extract(text)
        assert "Machine Learning" in skills
        assert "Deep Learning" in skills
        assert "Natural Language Processing" in skills
        assert "PostgreSQL" in skills

    def test_categorization(self, extractor):
        text = "Tech stack: Python, React, AWS, Docker, MongoDB, PyTorch, Git"
        skills, cat = extractor.extract(text)
        assert "programming_languages" in cat
        assert "Python" in cat["programming_languages"]
        assert "frameworks_and_libraries" in cat
        assert "React" in cat["frameworks_and_libraries"]
        assert "cloud_and_devops" in cat
        assert "AWS" in cat["cloud_and_devops"] or "Docker" in cat["cloud_and_devops"]


class TestEducationExtractor:
    @pytest.fixture
    def extractor(self):
        return EducationExtractor()

    def test_btech_degree_extraction(self, extractor):
        text = "B.Tech in Computer Science and Engineering | ABC Institute of Technology | 2018 - 2022 | CGPA: 8.9/10"
        entries = extractor.extract(text)
        assert len(entries) >= 1
        entry = entries[0]
        assert entry.degree == "B.Tech"
        assert "Institute Of Technology" in (entry.institution or "")
        assert entry.start_year == "2018"
        assert entry.end_year == "2022"
        assert "8.9" in (entry.gpa_or_score or "")

    def test_masters_degree_extraction(self, extractor):
        text = "M.S. in Data Science, Stanford University (2021 - 2023) - GPA: 3.9/4.0"
        entries = extractor.extract(text)
        assert len(entries) >= 1
        assert entries[0].degree == "M.S."
        assert entries[0].institution == "Stanford University"
        assert entries[0].end_year == "2023"


class TestExperienceExtractor:
    @pytest.fixture
    def extractor(self):
        return ExperienceExtractor()

    def test_experience_parsing(self, extractor):
        lines = [
            "Senior Software Engineer | TechCorp Solutions (Bangalore, India) | Jan 2023 - Present",
            "• Architected scalable microservices handling 10M daily requests.",
            "• Led team of 6 engineers."
        ]
        entries = extractor.extract("\n".join(lines), section_lines=lines)
        assert len(entries) >= 1
        entry = entries[0]
        assert entry.title == "Senior Software Engineer"
        assert entry.company == "TechCorp Solutions"
        assert entry.is_current is True
        assert len(entry.responsibilities) >= 1

    def test_internship_and_blacklist_filtering(self, extractor):
        lines = [
            "• Machine Learning & AI Intern, ICT Academy of Kerala – Worked on data preprocessing, feature engineering."
        ]
        entries = extractor.extract("\n".join(lines), section_lines=lines, candidate_name="Shinas Samoon")
        assert len(entries) >= 1
        assert "Intern" in entries[0].title
        assert entries[0].company == "ICT Academy of Kerala"
        
        # Test blacklist excludes education
        bad_lines = ["Higher Secondary Education 2019 – 2021 Rahmania HSS For Handicapped, Kozhikode 95%"]
        bad_entries = extractor.extract("\n".join(bad_lines), section_lines=bad_lines, candidate_name="Shinas Samoon")
        assert len(bad_entries) == 0


class TestSectionSegmenter:
    @pytest.fixture
    def segmenter(self):
        return SectionSegmenter()

    def test_segmentation(self, segmenter):
        lines = [
            "Shinas Samoon",
            "shinassamooncvd@gmail.com",
            "EDUCATION",
            "Bachelor of Technology in Electronics and Communication Engineering 2022 – 2026",
            "SOFTWARE PROJECTS",
            "UWB Based Indoor Activity Monitoring for Elderly Care",
            "INTERNSHIPS & CERTIFICATIONS",
            "• Machine Learning & AI Intern, ICT Academy of Kerala",
            "TECHNICAL SKILLS",
            "Languages: Python, JavaScript"
        ]
        sections = segmenter.segment(lines)
        assert len(sections["education"]) >= 1
        assert len(sections["projects"]) >= 1
        assert len(sections["experience"]) >= 1 or len(sections["certifications"]) >= 1
        assert len(sections["skills"]) >= 1
