"""
Data models for structured resume information extraction.
Uses Pydantic v2 for type safety, validation, and JSON serialization.
"""

from typing import List, Optional, Dict, Any
from pydantic import BaseModel, Field


class EducationEntry(BaseModel):
    """Represents a single education qualification."""
    degree: Optional[str] = Field(None, description="Degree or certification name (e.g. B.Tech, M.S., High School)")
    institution: Optional[str] = Field(None, description="University, college, or school name")
    field_of_study: Optional[str] = Field(None, description="Major, department, or specialization (e.g. Computer Science)")
    start_year: Optional[str] = Field(None, description="Start year or date")
    end_year: Optional[str] = Field(None, description="Graduation year, end date, or 'Present'")
    gpa_or_score: Optional[str] = Field(None, description="GPA, CGPA, or percentage achieved")
    raw_text: Optional[str] = Field(None, description="Original unparsed text block for traceability")


class ExperienceEntry(BaseModel):
    """Represents a single work experience or job role."""
    title: Optional[str] = Field(None, description="Job title or role designation")
    company: Optional[str] = Field(None, description="Company or organization name")
    location: Optional[str] = Field(None, description="City, country or Remote")
    start_date: Optional[str] = Field(None, description="Start date (e.g. Jun 2021)")
    end_date: Optional[str] = Field(None, description="End date (e.g. Present, Dec 2023)")
    is_current: bool = Field(False, description="Whether this is the candidate's current role")
    responsibilities: List[str] = Field(default_factory=list, description="Bullet points or key responsibilities")
    raw_text: Optional[str] = Field(None, description="Original unparsed text block for traceability")


class ContactInfo(BaseModel):
    """Candidate contact details."""
    email: Optional[str] = Field(None, description="Primary email address")
    phone: Optional[str] = Field(None, description="Standardized phone number")
    linkedin: Optional[str] = Field(None, description="LinkedIn profile URL or handle")
    github: Optional[str] = Field(None, description="GitHub profile URL or handle")
    portfolio_urls: List[str] = Field(default_factory=list, description="Portfolio or personal websites")
    location: Optional[str] = Field(None, description="City, state, or country if detected in header")


class ResumeData(BaseModel):
    """
    Standard structured schema for resume extraction.
    Matches the required schema with mandatory fields at top level and detailed bonus sections.
    """
    name: Optional[str] = Field(None, description="Candidate's full name")
    email: Optional[str] = Field(None, description="Candidate's email address")
    phone: Optional[str] = Field(None, description="Candidate's contact phone number")
    skills: List[str] = Field(default_factory=list, description="List of technical and domain skills")
    
    # Bonus structured fields
    education: List[EducationEntry] = Field(default_factory=list, description="Educational background entries")
    experience: List[ExperienceEntry] = Field(default_factory=list, description="Work experience and employment history")
    total_experience_years: Optional[float] = Field(None, description="Calculated total years of experience")
    designations: List[str] = Field(default_factory=list, description="List of job titles / designations")
    company_names: List[str] = Field(default_factory=list, description="List of companies worked at")
    linkedin: Optional[str] = Field(None, description="LinkedIn profile URL or username")
    github: Optional[str] = Field(None, description="GitHub profile URL or username")
    portfolio_urls: List[str] = Field(default_factory=list, description="Other personal portfolio / blog links")
    
    # Categorized skills breakdown for deeper insight
    categorized_skills: Dict[str, List[str]] = Field(
        default_factory=dict, 
        description="Skills categorized by domain (e.g. Languages, Frameworks, Databases, Cloud, Tools, ML/AI)"
    )
    
    # Metadata
    metadata: Dict[str, Any] = Field(
        default_factory=dict,
        description="Extraction metadata (filename, page count, parser engine, extraction confidence notes)"
    )

    def to_minimal_dict(self) -> Dict[str, Any]:
        """Returns minimal JSON structure as requested in the assignment sample."""
        res: Dict[str, Any] = {
            "name": self.name,
            "email": self.email,
            "phone": self.phone,
            "skills": self.skills,
            "education": [
                {k: v for k, v in edu.model_dump().items() if v is not None and k != "raw_text"}
                for edu in self.education
            ],
            "experience": [
                {k: v for k, v in exp.model_dump().items() if v is not None and k != "raw_text"}
                for exp in self.experience
            ]
        }
        if self.linkedin:
            res["linkedin"] = self.linkedin
        if self.github:
            res["github"] = self.github
        return res

    def to_summary_dict(self) -> Dict[str, Any]:
        """
        Returns aggregated profile summary dictionary with calculated experience,
        universities, designations, degrees, and company history.
        """
        universities = [edu.institution for edu in self.education if edu.institution]
        degrees = [edu.degree for edu in self.education if edu.degree]
        
        return {
            "email": self.email,
            "phone": self.phone,
            "name": self.name,
            "total_exp": self.total_experience_years or 0.0,
            "university": list(dict.fromkeys(universities)),
            "designition": self.designations,
            "degree": list(dict.fromkeys(degrees)),
            "skills": self.skills,
            "Companies worked at": self.company_names
        }

    def to_resumeparse_dict(self) -> Dict[str, Any]:
        """Alias for to_summary_dict."""
        return self.to_summary_dict()
