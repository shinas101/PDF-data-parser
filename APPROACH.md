# Technical Approach & Design Architecture

## 1. Executive Summary

This system is an enterprise-grade, deterministic, **non-LLM Resume Information Extraction Engine** designed to parse unstructured resume documents across diverse domains and extract structured candidate profiles into validated JSON schemas.

### Zero External LLM Policy
In strict compliance with evaluation criteria, this solution **does not rely on external Generative AI or Large Language Model APIs** (e.g. OpenAI, Anthropic, Gemini). Instead, it employs:
- High-fidelity **PDF & DOCX document layout loaders** with native **PaddleOCR fallback** for scanned files.
- **Semantic section boundary classification** to partition resumes into isolated logical blocks.
- **Deterministic rule-based NLP, regular expressions, and gazetteers** (1,500+ curated technical skills).
- **Multi-tier disambiguation heuristics** to eliminate false positives between educational institutions, degrees, and work experience.
- Strict schema validation using **Pydantic v2**.

---

## 2. End-to-End Pipeline Architecture

```
                       ┌───────────────────────────────┐
                       │   Input Resume (.pdf / .docx)  │
                       └───────────────┬───────────────┘
                                       │
                                       ▼
                     ┌───────────────────────────────────┐
                     │     Multi-Format Document Loader  │
                     │  ├── PDFLoader (pdfplumber/pypdf) │
                     │  ├── PaddleOCR (Scanned Bitmaps)  │
                     │  └── DOCXLoader (python-docx)     │
                     └─────────────────┬─────────────────┘
                                       │
                                       ▼
                     ┌───────────────────────────────────┐
                     │   Text & Layout Normalization     │
                     │  ├── Unicode NFKD Normalization   │
                     │  ├── CID Glyph Artifact Cleanup   │
                     │  └── Bullet & Whitespace Hygiene  │
                     └─────────────────┬─────────────────┘
                                       │
                                       ▼
                     ┌───────────────────────────────────┐
                     │      Semantic Section Segmenter   │
                     │  ├── Header / Contact Block       │
                     │  ├── Skills (Languages/Tools/etc) │
                     │  ├── Work Experience & Internships│
                     │  ├── Education & Certifications   │
                     │  └── Projects & Publications      │
                     └─────────────────┬─────────────────┘
                                       │
         ┌─────────────────────────────┼─────────────────────────────┐
         │                             │                             │
         ▼                             ▼                             ▼
┌──────────────────┐          ┌──────────────────┐          ┌──────────────────┐
│ ContactExtractor │          │  NameExtractor   │          │ SkillsExtractor  │
│  - RFC 5322 Email│          │  - Multi-tier pos│          │  - 1500+ Taxonomy│
│  - E.164 / +91   │          │  - Honorific/NER │          │  - Symbol-safe   │
│  - LinkedIn/GH   │          │  - Blacklist filt│          │  - Categorization│
└────────┬─────────┘          └────────┬─────────┘          └────────┬─────────┘
         │                             │                             │
         └─────────────────────────────┼─────────────────────────────┘
                                       │
         ┌─────────────────────────────┴─────────────────────────────┐
         │                                                           │
         ▼                                                           ▼
┌───────────────────────────────────┐               ┌───────────────────────────────────┐
│        EducationExtractor         │               │        ExperienceExtractor        │
│  - Degree Catalog (B.Tech, MS, HS)│               │  - Timeline & Role Detection      │
│  - Institution Gazetteers         │               │  - Company & Location Delimiters  │
│  - GPA / CGPA / Score Normalizer  │               │  - Blacklist & False-Positive Guard│
│  - Multi-tier Degree Separation   │               │  - Verified Duration Calculation  │
└─────────────────┬─────────────────┘               └─────────────────┬─────────────────┘
                  │                                                   │
                  └─────────────────────────┬─────────────────────────┘
                                            │
                                            ▼
                           ┌─────────────────────────────────┐
                           │    Pydantic Schema Validation   │
                           │   (ResumeData & Sub-entities)   │
                           └────────────────┬────────────────┘
                                            │
                                            ▼
                           ┌─────────────────────────────────┐
                           │ Structured JSON / Summary Dict  │
                           │ Web UI / CLI / REST API Outputs │
                           └─────────────────────────────────┘
```

---

## 3. Detailed Extraction Methodologies

### 3.1 Document Ingestion & Optical Character Recognition
- **Digital PDFs**: `pdfplumber` performs layout-aware bounding-box character extraction to preserve natural reading order in multi-column layouts. Streams fall back to `pypdf` if fonts are corrupt.
- **Scanned & Image-based PDFs (PaddleOCR)**: When extracted digital text is below 40 characters (indicative of flat scans or image exports), the pipeline automatically triggers `PaddleOCRLoader`:
  - Rasterizes PDF pages into 200 DPI RGB bitmaps.
  - Applies orientation and angle classification (`cls=True`) to correct skewed documents.
  - Groups bounding boxes by vertical ($y$) coordinates and sorts horizontally ($x$) to reconstruct clean text lines.
- **DOCX Documents**: Ingests paragraph XML streams and table grids (flattening nested matrices commonly used for skill lists).
- **Text Normalization**: Strips font encoding artifacts (`(cid:127)`), normalizes Unicode spaces (`\xa0` $\to$ `' '`), unifies bullet point glyphs (`•`, `\u2022`, `\u25cf`), and removes excessive blank lines.

---

### 3.2 Full Name Extraction
Extracting candidate names without LLMs is accomplished via a 4-tier heuristic hierarchy:
1. **Tier 1 (Explicit Prefix Match)**: Direct patterns matching `Name: <Candidate Name>` or `Full Name: ...`.
2. **Tier 2 (Header Position Analysis)**: Inspects the top 5 non-empty lines of the document. Resumes universally present candidate names prominently in the header.
3. **Tier 3 (Candidate Token Filtering & Honorific Stripping)**:
   - Strips honorifics (`Mr.`, `Ms.`, `Dr.`) and credential suffixes (`PMP`, `Ph.D.`, `CFA`).
   - Validates casing (Title Case / UPPERCASE), word counts (2–4 tokens), and rejects names intersecting with header blacklists (`Resume`, `Curriculum Vitae`, `Software Engineer`, `Kozhikode`, `India`).
4. **Tier 4 (spaCy NER Integration)**: When available, runs spaCy's `PERSON` entity recognition over candidate header snippets.

---

### 3.3 Contact Details & Social Profiles
- **Email Address**: RFC 5322-compliant regex with false-positive suppression (filtering out image filenames and web URLs).
- **Phone Number**: Multi-pattern matcher supporting:
  - International E.164 format (`+1 415 555 2671`, `+44 7911 123456`).
  - Indian mobile formats (`+91 9876543210`, `91-7736634151`, `09876543210`).
  - US/Standard 10-digit formats `(XXX) XXX-XXXX` and `XXX-XXX-XXXX`.
  - Digit count validation (10 to 13 digits) to prevent date ranges (e.g. `2019-2023`) from matching.
- **LinkedIn & GitHub**: Regex extracts profile URLs and `@handles`, canonicalizing them to standardized URL formats (`https://linkedin.com/in/<username>` and `https://github.com/<username>`).
- **Portfolio & Web Links**: Extracts personal portfolios while filtering common third-party platforms.

---

### 3.4 Skills Extraction & Categorization (1,500+ Skill Ontology)
- **Comprehensive Ontology**: Compiled dictionary of 1,500+ curated technical and domain skills categorized across 7 key tracks:
  1. *Programming Languages* (Python, C++, Rust, Go, TypeScript, Java...)
  2. *Frameworks & Libraries* (React, Next.js, FastAPI, PyTorch, LangChain, Tailwind...)
  3. *Databases & Storage* (PostgreSQL, MongoDB, Redis, ChromaDB, Cassandra...)
  4. *Cloud & DevOps* (AWS, GCP, Kubernetes, Docker, Terraform, CI/CD...)
  5. *AI / ML & Data Science* (NLP, RAG, Computer Vision, Scikit-Learn, Feature Engineering...)
  6. *Tools & Methodologies* (Git, Postman, Linux, Agile, Microservices, REST APIs...)
  7. *Soft Skills & Leadership* (Problem Solving, Collaboration, Communication...)
- **Boundary-Safe Matching**: Specialized negative lookaround regexes ensure special-character skills (e.g. `C++`, `C#`, `.NET`, `Node.js`, `CI/CD`) match accurately without colliding with single characters (`C`, `.`).
- **Greedy Longest Match**: Longer multi-token skills (`Natural Language Processing`, `Object-Oriented Programming`) take precedence over sub-tokens (`Language`, `Programming`).

---

### 3.5 Education Extraction & Disambiguation
- **Degree Catalog**: Comprehensive pattern matching for Bachelor's (`B.Tech`, `B.E.`, `B.S.`, `B.Sc`, `BCA`), Master's (`M.Tech`, `M.S.`, `MBA`, `MCA`), Doctorates (`Ph.D.`), and Schooling levels (`Higher Secondary`, `High School`, `Class XII`, `Class X`).
- **Acronym Collision Prevention**: Word-boundary constraints prevent institution acronyms (e.g. `L.B.S College of Engineering`) from falsely triggering a `B.S.` degree match.
- **Institution Recognition & Cleaning**: Matches university tokens (`College of Engineering`, `Institute of Technology`, `HSS`, `School`), and strips trailing noise (e.g. `CGPA: 7.1`, `95%`).
- **Multi-Tier Degree Splitting**: Parses multiple distinct education milestones (Undergraduate + Higher Secondary + High School) into discrete structured records.

---

### 3.6 Work Experience & Duration Metrics
- **Job Role & Title Ranking**: Prioritizes specific titles (`Machine Learning & AI Intern`, `Senior DevOps Engineer`, `Full-Stack Developer`) over generic terms (`Developer`, `Intern`).
- **Company & Location Extraction**: Discovers employers across standard delimiters (`Title, Company – Description`, `Title at Company`, `Title | Company (Location)`).
- **Company Blacklisting**: Strict exclusion prevents candidate names, degrees (`Higher Secondary Education`, `B.Tech`), and locations from being falsely categorized as companies.
- **Verified Experience Calculation**: Aggregates date ranges (`Jan 2021 - Present`, `2022 - 2024`) strictly from validated employment and internships, avoiding inflation from academic year spans.

---

## 4. Key Assumptions

1. **Document Format**: Resumes are provided in standard `.pdf` (digital or scanned image) or `.docx` formats.
2. **Language**: Resumes are authored primarily in English.
3. **Header Placement**: Candidate contact information and primary name appear within the first 25% of the document.
4. **Standard Calendar Conventions**: Dates adhere to Gregorian month/year or year-range representations (`2022 – 2026`, `Jun 2021 - Present`, `08/2020 - 12/2022`).

---

## 5. System Strengths & Limitations

| Strength / Capability | Details |
| :--- | :--- |
| **Zero-Latency Execution** | Complete parsing runs in 30–70 ms locally with zero cloud API costs. |
| **Deterministic & Non-LLM** | 100% reproducible results without hallucination or model drift. |
| **Scanned PDF Support** | Built-in PaddleOCR fallback recovers text from image-only resumes. |
| **Indian & Global Format Support** | Handles `+91` phone numbers, `CGPA` grading, and multi-tier schooling (`HSS`/`SSLC`). |
| **Extensive Test Coverage** | 27 automated unit and integration tests validate parsing accuracy. |

| Limitation | Mitigation |
| :--- | :--- |
| **Non-Standard Multi-Layer Graphic Resumes** | Resumes with overlapping non-linear text boxes in graphical editors (e.g. Canva) can cause out-of-order text flow. *Mitigated via spatial sorting in layout extractors.* |
| **Novel / Unlisted Niche Skills** | New or proprietary technologies not in the 1,500-skill gazetteer. *Mitigated by dynamic extraction from dedicated `SKILLS` section lines.* |

---

## 6. Extensibility & Future Roadmap

1. **Local Semantic Embeddings**: Integrate lightweight local embedding models (e.g. `FastText` or `SentenceTransformers`) for zero-shot synonym mapping of emerging skills without external network calls.
2. **Local ONNX LayoutLM**: Optional integration with local ONNX-runtime layout models for bounding-box visual entity extraction on complex multi-column documents.
3. **Multilingual Gazetteers**: Expand the ontology to support multilingual resume formats across European and Asian languages.
