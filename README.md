# Resume Information Extraction System

[![Python 3.10+](https://img.shields.io/badge/python-3.10+-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Tests: Pytest](https://img.shields.io/badge/tests-27%20passed-brightgreen.svg)](https://docs.pytest.org/)
[![Non-LLM: Strict Rule-Based](https://img.shields.io/badge/NLP-Deterministic%20Non--LLM-green.svg)]()

A high-precision, production-grade **Resume Information Extraction System** built in Python. It parses resumes in both **PDF** (digital & scanned) and **DOCX** formats and extracts structured candidate data into a validated JSON format using deterministic rule-based NLP, regular expressions, lexical ontologies, and heuristic section segmenters.

> **Zero External LLM Dependencies**: In strict compliance with the assignment guidelines, this system **does not** send any data to external Generative AI or LLM services (e.g., OpenAI, ChatGPT, Gemini, Claude). All parsing, extraction, and validation execute completely locally and deterministically.

---

## 📸 Screenshots

### 1. Modern Minimalist Upload Interface
![Resume Parser Home UI](docs/images/app_home.png)

### 2. Instant Structured JSON Output
![Extracted JSON Results](docs/images/json_output.png)

### 3. Interactive API Documentation
![API Documentation](docs/images/api_documentation.png)

---

## 📋 Features & Extracted Schema

### Mandatory Fields
- **Full Name**: Multi-tier header positioning, honorific stripping, entity filtering, and heuristic validation.
- **Email Address**: RFC 5322 regex matching with false-positive filtering.
- **Phone Number**: International E.164, Indian `+91`, and US formatted numbers with digit validation.
- **Skills**: Ontology of **1,500+ curated technical and domain skills** across 7 domains with boundary-safe token matching (`C++`, `C#`, `.NET`, `Node.js`, `CI/CD`).

### Bonus Fields
- **Education Qualifications**: Degree catalog (`B.Tech`, `M.S.`, `Ph.D.`, `B.S.`, etc.), institution recognition, fields of study, graduation year ranges, and GPA/CGPA scores.
- **Work Experience**: Job title hierarchy ranking, company and location extraction, date ranges (`Jan 2021 - Present`), current role detection, and bullet-point responsibility segmentation.
- **LinkedIn Profile**: Profile URLs and `@handles` canonicalized to `https://linkedin.com/in/<username>`.
- **GitHub Profile**: Profile URLs and handles canonicalized to `https://github.com/<username>`.
- **Categorized Skills**: Breakdown into *Programming Languages, Frameworks, Cloud & DevOps, Databases, AI/ML, Tools, Soft Skills*.
- **Extraction Metadata**: File format, parsing engine, page count, and section mapping.

---

## 🏗️ Project Architecture

```
internship_assesment/
├── src/
│   ├── __init__.py
│   ├── models.py                     # Pydantic v2 schemas (ResumeData, EducationEntry, ExperienceEntry)
│   ├── parser.py                     # Core ResumeParser orchestrator engine
│   ├── loaders/                      # Multi-format document ingestion
│   │   ├── __init__.py               # Loader factory
│   │   ├── base.py                   # BaseLoader and DocumentContent abstractions
│   │   ├── pdf_loader.py             # pdfplumber + pypdf layout-aware extraction
│   │   └── docx_loader.py            # python-docx paragraph and table extraction
│   ├── extractors/                   # Deterministic non-LLM extraction engines
│   │   ├── __init__.py
│   │   ├── contact_extractor.py      # Email, Phone, LinkedIn, GitHub regex & validation
│   │   ├── name_extractor.py         # Multi-tiered name extraction heuristics & NER
│   │   ├── skills_extractor.py       # 1500+ token gazetteer & domain taxonomy matcher
│   │   ├── education_extractor.py    # Degree taxonomy, institution & GPA parser
│   │   ├── experience_extractor.py   # Work timeline segmenter, role/company parser
│   │   └── section_segmenter.py      # Semantic section boundary classifier
│   ├── data/
│   │   └── skills_database.json      # Categorized skills ontology dictionary
│   └── ui/
│       └── app.py                    # Interactive Web Dashboard & FastAPI REST server
├── sample_resumes/                   # Realistic test resumes across diverse domains
│   ├── sample_resume_1_software_engineer.pdf
│   ├── sample_resume_1_software_engineer.docx
│   ├── sample_resume_2_data_scientist.pdf
│   ├── sample_resume_2_data_scientist.docx
│   ├── sample_resume_3_devops_engineer.pdf
│   └── sample_resume_3_devops_engineer.docx
├── sample_outputs/                   # Structured JSON outputs for all test resumes
│   ├── sample_resume_1_software_engineer.json
│   ├── sample_resume_2_data_scientist.json
│   └── sample_resume_3_devops_engineer.json
├── scripts/
│   └── generate_sample_resumes.py    # Programmatic generator for realistic test resumes
├── tests/                            # Automated test suite (23 unit & integration tests)
│   ├── test_extractors.py
│   ├── test_loaders.py
│   └── test_end_to_end.py
├── main.py                           # Command-line interface (CLI) for single & batch parsing
├── requirements.txt                  # Python dependencies
├── APPROACH.md                       # In-depth technical methodology, assumptions & limitations
└── README.md                         # Setup and execution guide
```

---

## 🚀 Getting Started

### 1. Prerequisites
- Python 3.10 or higher
- pip package manager

### 2. Installation
Clone or extract the repository, and install the required dependencies:

```bash
# Navigate to the workspace directory
cd internship_assesment

# Install dependencies
python3 -m pip install -r requirements.txt
```

---

## 💻 Usage

### 1. Command Line Interface (CLI)

#### Parse a Single Resume (PDF or DOCX):
```bash
python3 main.py --file sample_resumes/sample_resume_1_software_engineer.pdf
```

#### Export Structured JSON to a File:
```bash
python3 main.py --file sample_resumes/sample_resume_1_software_engineer.pdf --output output.json
```

#### Batch Process an Entire Directory:
```bash
python3 main.py --dir sample_resumes/ --output-dir sample_outputs/
```

#### Output Minimal Schema (Matching assignment prompt format):
```bash
python3 main.py --file sample_resumes/sample_resume_1_software_engineer.pdf --minimal
```

---

### 2. Python API Usage

#### Standard Object & Assignment Schema:
```python
from src.parser import ResumeParser

# Initialize the parser engine
parser = ResumeParser()

# Parse PDF or DOCX file
resume_data = parser.parse("sample_resumes/sample_resume_1_software_engineer.pdf")

# Access mandatory fields
print(f"Name: {resume_data.name}")
print(f"Email: {resume_data.email}")
print(f"Phone: {resume_data.phone}")
print(f"Skills ({len(resume_data.skills)}): {', '.join(resume_data.skills[:5])}")

# Access bonus fields
print(f"Total Experience: {resume_data.total_experience_years} years")
print(f"Designations: {resume_data.designations}")
print(f"Companies: {resume_data.company_names}")
print(f"LinkedIn: {resume_data.linkedin}")
print(f"GitHub: {resume_data.github}")
for edu in resume_data.education:
    print(f"Education: {edu.degree} from {edu.institution} ({edu.end_year})")
for exp in resume_data.experience:
    print(f"Experience: {exp.title} at {exp.company} ({exp.start_date} - {exp.end_date})")

# Convert to JSON string
json_output = parser.parse_to_json("sample_resumes/sample_resume_1_software_engineer.pdf", indent=2)
```

#### Aggregated Career Profile & Summary Schema:
You can also generate a consolidated profile dictionary with calculated experience and categorized lists:

```python
from src.parser import ResumeParser

parser = ResumeParser()
resume_data = parser.parse("sample_resumes/sample_resume_1_software_engineer.pdf")

# Generate aggregated summary dictionary
summary = resume_data.to_summary_dict()
print(summary)
# Output:
# {
#   "name": "Aarav Sharma",
#   "email": "aarav.sharma@example.com",
#   "phone": "+91 9876543210",
#   "total_exp": 4.1,
#   "university": ["Institute Of Technology"],
#   "designition": ["Senior Software Engineer", "Software Developer"],
#   "degree": ["B.Tech"],
#   "skills": ["Python", "FastAPI", "React", ...],
#   "Companies worked at": ["TechCorp Solutions", "Nexa Software"]
# }
```

---

### 3. Interactive Web Dashboard & REST API

The system comes with a modern, glassmorphic interactive web dashboard and REST API built with FastAPI:

```bash
python3 -m uvicorn src.ui.app:app --host 127.0.0.1 --port 8000 --reload
```

Open your browser at **`http://localhost:8000`** to:
1. Drag and drop any `.pdf` or `.docx` resume for instant parsing.
2. Switch between **Visual Dashboard** (avatars, categorized skill tags, timelines) and **Structured JSON** view.
3. Test preloaded sample resumes with a single click.
4. Copy or download the generated structured JSON.

#### REST API Endpoints:
- `POST /api/extract`: Accepts multipart file upload (`.pdf` or `.docx`), returns structured `ResumeData` JSON.
- `GET /api/samples`: Lists available sample test resumes.
- `GET /api/samples/{name}`: Returns parsed JSON for a specific sample resume.
- `GET /docs`: Interactive Swagger API documentation.

---

## 🧪 Running Automated Tests

Run the complete test suite containing 27 unit and integration tests:

```bash
python3 -m pytest
```

All 27 tests validate:
- Name extraction heuristics, prefix parsing, and entity exclusion.
- Contact extraction (Email RFC validation, US/UK/Indian phone formats, social handles).
- Special symbol skill recognition (`C++`, `C#`, `.NET`, `Node.js`, `CI/CD`) and categorization.
- Education degree taxonomy, institution name regexes, and GPA extraction.
- Work experience timelines, job titles, and bullet point parsing.
- End-to-end PDF and DOCX parsing integrity against ground truth.

---

## 📊 Sample Resumes & Outputs

The repository includes 3 distinct realistic test profiles formatted in both `.pdf` and `.docx`:

| # | Resume Profile | Formats | Output JSON |
|---|----------------|---------|-------------|
| 1 | **Senior Full-Stack Software Engineer** (Aarav Sharma) | `.pdf`, `.docx` | [sample_output_1.json](sample_outputs/sample_resume_1_software_engineer.json) |
| 2 | **Lead Data Scientist & ML Researcher** (Elena Rostova) | `.pdf`, `.docx` | [sample_output_2.json](sample_outputs/sample_resume_2_data_scientist.json) |
| 3 | **DevOps & Cloud Infrastructure Engineer** (David K. Miller) | `.pdf`, `.docx` | [sample_output_3.json](sample_outputs/sample_resume_3_devops_engineer.json) |

### Sample JSON Output Format:
```json
{
  "name": "Aarav Sharma",
  "email": "aarav.sharma@example.com",
  "phone": "+91 9876543210",
  "skills": [
    "Agile", "AWS", "C", "C++", "CI/CD", "CSS", "Django",
    "Docker", "FastAPI", "Git", "Kubernetes", "PostgreSQL",
    "Python", "React", "Redis", "TypeScript"
  ],
  "education": [
    {
      "degree": "B.Tech",
      "institution": "Institute Of Technology",
      "field_of_study": "Computer Science And Engineering",
      "start_year": "2018",
      "end_year": "2022",
      "gpa_or_score": "8.9/10"
    }
  ],
  "experience": [
    {
      "title": "Senior Software Engineer",
      "company": "TechCorp Solutions",
      "location": "Bangalore, India",
      "start_date": "Jan 2023",
      "end_date": "Present",
      "is_current": true,
      "responsibilities": [
        "Architected and deployed asynchronous microservices handling 10M+ daily API requests with 99.99% uptime.",
        "Engineered real-time notification engine with Redis Pub/Sub and WebSockets, cutting latency by 45%.",
        "Mentored a team of 6 junior engineers and established automated CI/CD deployment pipelines on AWS."
      ]
    }
  ],
  "linkedin": "https://linkedin.com/in/aarav-sharma-dev",
  "github": "https://github.com/aaravsharma"
}
```

---

## 📑 Approach, Assumptions & Limitations

For a detailed breakdown of the NLP techniques, regular expression strategies, heuristics, assumptions, and limitations, please refer to [APPROACH.md](APPROACH.md).
