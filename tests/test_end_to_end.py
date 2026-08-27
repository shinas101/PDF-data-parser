"""
End-to-end integration tests for ResumeParser on both PDF and DOCX documents.
Validates extraction of both mandatory and bonus fields.
"""

import json
import pytest
from pathlib import Path
from src.parser import ResumeParser
from src.models import ResumeData

SAMPLE_DIR = Path(__file__).parent.parent / "sample_resumes"


@pytest.fixture(scope="module")
def parser():
    return ResumeParser()


def test_e2e_resume_1_software_engineer_pdf(parser):
    path = SAMPLE_DIR / "sample_resume_1_software_engineer.pdf"
    assert path.exists()

    data: ResumeData = parser.parse(path)

    # Mandatory Fields
    assert data.name == "Aarav Sharma"
    assert data.email == "aarav.sharma@example.com"
    assert data.phone is not None and "9876543210" in data.phone.replace(" ", "")
    assert len(data.skills) > 10
    assert any("Python" in s for s in data.skills)
    assert any("FastAPI" in s for s in data.skills)
    assert any("React" in s for s in data.skills)

    # Bonus Fields
    assert data.linkedin == "https://linkedin.com/in/aarav-sharma-dev"
    assert data.github == "https://github.com/aaravsharma"
    assert len(data.education) >= 1
    assert data.education[0].degree == "B.Tech"
    assert len(data.experience) >= 1

    # Minimal JSON verification
    minimal = json.loads(parser.parse_to_json(path, minimal=True))
    assert "name" in minimal
    assert "email" in minimal
    assert "phone" in minimal
    assert "skills" in minimal
    assert "education" in minimal


def test_e2e_resume_2_data_scientist_docx(parser):
    path = SAMPLE_DIR / "sample_resume_2_data_scientist.docx"
    assert path.exists()

    data: ResumeData = parser.parse(path)

    # Mandatory Fields
    assert data.name == "Elena Rostova"
    assert data.email == "elena.rostova@datascience.io"
    assert data.phone is not None and "555" in data.phone
    assert len(data.skills) > 10
    assert any("Machine Learning" in s for s in data.skills)
    assert any("PyTorch" in s for s in data.skills)

    # Bonus Fields
    assert data.linkedin == "https://linkedin.com/in/elena-rostova-ai"
    assert data.github == "https://github.com/erostova"
    assert len(data.education) >= 1
    assert any(edu.degree == "M.S." for edu in data.education)


def test_e2e_resume_3_devops_engineer_pdf(parser):
    path = SAMPLE_DIR / "sample_resume_3_devops_engineer.pdf"
    assert path.exists()

    data: ResumeData = parser.parse(path)

    # Mandatory Fields
    assert data.name == "David K Miller"
    assert data.email == "david.miller@cloudops.net"
    assert data.phone is not None and "7911" in data.phone
    assert len(data.skills) > 10
    assert any("Kubernetes" in s for s in data.skills)
    assert any("AWS" in s for s in data.skills)

    # Bonus Fields
    assert data.linkedin == "https://linkedin.com/in/david-miller-cloud"
    assert data.github == "https://github.com/davidkmiller"
    assert len(data.experience) >= 1
    assert data.total_experience_years is not None
    assert len(data.designations) >= 1
    assert len(data.company_names) >= 1


def test_summary_dict_extraction():
    from src.parser import ResumeParser

    parser = ResumeParser()
    path = SAMPLE_DIR / "sample_resume_1_software_engineer.pdf"
    data = parser.parse(path)
    res = data.to_summary_dict()

    assert isinstance(res, dict)
    assert res["name"] == "Aarav Sharma"
    assert res["email"] == "aarav.sharma@example.com"
    assert "9876543210" in res["phone"].replace(" ", "")
    assert isinstance(res["skills"], list) and len(res["skills"]) > 5
    assert isinstance(res["university"], list)
    assert isinstance(res["designition"], list) and len(res["designition"]) >= 1
    assert isinstance(res["degree"], list) and "B.Tech" in res["degree"]
    assert isinstance(res["Companies worked at"], list) and "TechCorp Solutions" in res["Companies worked at"]
    assert isinstance(res["total_exp"], (int, float)) and res["total_exp"] > 0


def test_custom_student_intern_resume_pattern():
    from src.extractors import EducationExtractor, ExperienceExtractor, SectionSegmenter

    segmenter = SectionSegmenter()
    edu_extractor = EducationExtractor()
    exp_extractor = ExperienceExtractor()

    text = """SHINAS SAMOON
• +91 7736634151 shinassamooncvd@gmail.com
• github.com/shinas101 linkedin.com/in/shinas-samoon
Kozhikode, Kerala, India

PROFESSIONAL SUMMARY
Engineering undergraduate with experience in backend development, REST APIs, machine learning.

EDUCATION
Bachelor of Technology in Electronics and Communication Engineering 2022 – 2026
L.B.S College of Engineering Kasaragod CGPA: 7.1

Higher Secondary Education 2019 – 2021
Rahmania HSS For Handicapped, Kozhikode 95%

High School Education 2018 – 2019
P.T.M.H.S Kodiyathur, Kozhikode 90%

SOFTWARE PROJECTS
UWB Based Indoor Activity Monitoring for Elderly Care
• Developed a real-time indoor monitoring system using UWB transceivers.

INTERNSHIPS & CERTIFICATIONS
• Machine Learning & AI Intern, ICT Academy of Kerala – Worked on data preprocessing, feature engineering.
• Completed Python Training Program organized by L.B.S College of Engineering Kasaragod.
"""

    lines = [l.strip() for l in text.splitlines() if l.strip()]
    sections = segmenter.segment(lines)

    # 1. Verify Section Segmentation
    assert len(sections["education"]) >= 1
    assert len(sections["projects"]) >= 1
    assert len(sections["experience"]) >= 1

    # 2. Verify Education Extraction
    edu_entries = edu_extractor.extract(text, section_lines=sections["education"])
    degrees = [e.degree for e in edu_entries if e.degree]
    assert "B.Tech" in degrees
    assert "Higher Secondary" in degrees or "High School" in degrees
    # Make sure B.S. is not falsely extracted
    assert "B.S." not in degrees
    
    # Institutions
    institutions = [e.institution for e in edu_entries if e.institution]
    assert any("College Of Engineering" in inst for inst in institutions)

    # 3. Verify Experience Extraction
    exp_entries = exp_extractor.extract(text, section_lines=sections["experience"], candidate_name="Shinas Samoon")
    assert len(exp_entries) >= 1
    intern_entry = exp_entries[0]
    assert "Intern" in (intern_entry.title or "")
    assert intern_entry.company == "ICT Academy of Kerala"

    # Make sure Education or Candidate Name are never listed as companies
    company_names = exp_extractor.extract_company_names(exp_entries)
    assert "SHINAS SAMOON" not in company_names
    assert "Higher Secondary Education" not in company_names
    assert "High School Education" not in company_names

