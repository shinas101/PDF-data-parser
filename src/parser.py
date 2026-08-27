"""
Core ResumeParser orchestrator class.
Coordinates document loaders, section segmenters, and rule-based NLP extractors.
"""

from pathlib import Path
from typing import Union, Dict, Any, Optional
import json

from src.loaders import get_loader_for_file, DocumentContent
from src.extractors import (
    ContactExtractor,
    NameExtractor,
    SkillsExtractor,
    EducationExtractor,
    ExperienceExtractor,
    SectionSegmenter
)
from src.models import ResumeData


class ResumeParser:
    """
    Main Resume Information Extraction engine.
    Completely non-LLM, fast, deterministic, and accurate.
    """

    def __init__(self, skills_db_path: Optional[Path] = None):
        self.section_segmenter = SectionSegmenter()
        self.contact_extractor = ContactExtractor()
        self.name_extractor = NameExtractor()
        self.skills_extractor = SkillsExtractor(skills_db_path) if skills_db_path else SkillsExtractor()
        self.education_extractor = EducationExtractor()
        self.experience_extractor = ExperienceExtractor()

    def parse(self, file_path: Union[str, Path]) -> ResumeData:
        """
        Parses a PDF or DOCX resume into structured ResumeData.
        
        Args:
            file_path: Path to the resume file (.pdf or .docx).
            
        Returns:
            ResumeData instance containing all extracted mandatory and bonus fields.
        """
        path = Path(file_path)
        if not path.exists():
            raise FileNotFoundError(f"Resume file not found at: {path}")

        # 1. Load document text and layout
        loader = get_loader_for_file(path)
        doc_content: DocumentContent = loader.load(path)

        # 2. Segment into sections
        sections = self.section_segmenter.segment(doc_content.lines)

        # 3. Extract contact details
        contacts = self.contact_extractor.extract(doc_content.raw_text, doc_content.lines)

        # 4. Extract full name
        header_lines = sections.get("header", [])
        name = self.name_extractor.extract(doc_content.lines, header_lines=header_lines)

        # 5. Extract skills (flat list + categorized breakdown)
        skills_list, categorized_skills = self.skills_extractor.extract(
            doc_content.raw_text,
            section_dict=sections
        )

        # 6. Extract education qualifications
        education_entries = self.education_extractor.extract(
            doc_content.raw_text,
            section_lines=sections.get("education", [])
        )

        # 7. Extract work experience timeline
        experience_entries = self.experience_extractor.extract(
            doc_content.raw_text,
            section_lines=sections.get("experience", []),
            candidate_name=name
        )
        total_exp_years = self.experience_extractor.calculate_total_experience_years(experience_entries)
        designations = self.experience_extractor.extract_designations(experience_entries)
        company_names = self.experience_extractor.extract_company_names(experience_entries)

        # 8. Assemble metadata
        metadata = {
            **doc_content.metadata,
            "extracted_sections": [k for k, v in sections.items() if v],
            "total_skills_detected": len(skills_list),
            "total_education_entries": len(education_entries),
            "total_experience_entries": len(experience_entries),
            "total_experience_years": total_exp_years
        }

        # 9. Return structured model
        return ResumeData(
            name=name,
            email=contacts.email,
            phone=contacts.phone,
            skills=skills_list,
            education=education_entries,
            experience=experience_entries,
            total_experience_years=total_exp_years,
            designations=designations,
            company_names=company_names,
            linkedin=contacts.linkedin,
            github=contacts.github,
            portfolio_urls=contacts.portfolio_urls,
            categorized_skills=categorized_skills,
            metadata=metadata
        )

    def parse_to_json(
        self,
        file_path: Union[str, Path],
        indent: int = 2,
        minimal: bool = False
    ) -> str:
        """
        Parses resume and returns JSON string representation.
        
        Args:
            file_path: Path to resume file.
            indent: JSON indentation spaces.
            minimal: If True, returns minimal format matching assignment prompt example.
        """
        data = self.parse(file_path)
        if minimal:
            return json.dumps(data.to_minimal_dict(), indent=indent, ensure_ascii=False)
        return data.model_dump_json(indent=indent)
