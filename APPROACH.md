# Resume Information Extraction System: Technical Approach, Assumptions & Limitations

## 1. System Overview

This system is an enterprise-grade, deterministic, **non-LLM Resume Information Extraction Engine** built entirely in Python. It accepts resumes in **PDF** and **DOCX** formats and produces structured, validated **JSON** representations conforming to strict schema definitions.

In compliance with the assignment constraints, no external Generative AI or Large Language Model APIs (e.g. OpenAI, Anthropic, Gemini) are used. All extraction is executed locally using **rule-based NLP, regular expressions, lexical ontologies, gazetteers, and heuristic sequence segmenters**.

---

## 2. Architecture & Pipeline

```
[ Input File (.pdf / .docx) ]
             │
             ▼
   [ Document Loader ]
   ├── PDFLoader (pdfplumber + pypdf fallback)
   └── DOCXLoader (python-docx table & paragraph parser)
             │
             ▼
   [ Text & Character Normalization ]
   ├── Unicode NFKD normalization
   ├── Symbol & CID bullet conversion (•, \u2022, (cid:127))
   └── Whitespace & line standardization
             │
             ▼
   [ Section Segmenter ]
   ├── Classify headings: Header, Summary, Skills, Experience, Education, Projects, etc.
             │
             ▼
   ┌──────────────────────────────────────────────────────────────┐
   │                  Parallel Extraction Engines                 │
   ├──────────────────────────────────────────────────────────────┤
   │ 1. ContactExtractor    │ RFC 5322 Email, E.164/Indian Phone  │
   │ 2. NameExtractor       │ Multi-tier Header + NER Heuristics  │
   │ 3. SkillsExtractor     │ 1,500+ Token Gazetteer & Taxonomy   │
   │ 4. EducationExtractor  │ Degree Regex + Institution Gazetteers│
   │ 5. ExperienceExtractor │ Timeline Segmenter + Role Matcher   │
   └──────────────────────────────────────────────────────────────┘
             │
             ▼
   [ Data Validation & Assembly ] (Pydantic v2 Schema)
             │
             ▼
[ Output: Structured JSON + CLI Summary + Web UI Dashboard ]
```

---

## 3. Extraction Methodology

### 3.1 Document Ingestion & Normalization
- **PDF Extraction**: Uses `pdfplumber` for layout-aware bounding box character extraction to preserve reading order in multi-column formats. Falls back to `pypdf`.
- **Scanned PDF & PaddleOCR Fallback**: When an image-only or scanned PDF is uploaded (extracted text < 40 characters), the system automatically triggers `PaddleOCRLoader`, rendering high-DPI page bitmaps, detecting text orientation with angle classification, and spatially sorting bounding boxes for text reconstruction.
- **DOCX Extraction**: Traverses both linear paragraphs and structured table grids (deduplicating merged cell content often used in skill matrices).
- **Text Normalization**: Strips PDF font artifacts (e.g., `(cid:127)`), normalizes Unicode non-breaking spaces (`\xa0`), unifies bullet point glyphs, and compresses consecutive blank lines.

### 3.2 Full Name Extraction
Non-LLM name extraction is notoriously challenging due to layout variations. A 4-tier heuristic hierarchy is used:
1. **Tier 1 (Explicit Prefix Match)**: Checks for `Name: <Candidate Name>` or `Full Name: ...`.
2. **Tier 2 (Header Position Analysis)**: Scans the top 6 non-empty lines of the document. Names are almost universally positioned at the very top.
3. **Tier 3 (Candidate Token Filtering)**: Cleans honorifics (`Mr.`, `Dr.`), suffixes (`PMP`, `Ph.D.`), and tests against a comprehensive stopword/blacklist (e.g., "Resume", "Curriculum Vitae", "Software Engineer", "University", "Bangalore").
4. **Tier 4 (spaCy NER Fallback)**: Uses spaCy's `PERSON` entity recognizer when available on candidate header snippets.

### 3.3 Contact Details (Email, Phone, LinkedIn, GitHub)
- **Email**: RFC 5322 regex pattern with boundary filtering to eliminate image file extensions or placeholder domains.
- **Phone Number**: Multi-pattern regex matching international numbers, US formats `(XXX) XXX-XXXX`, and Indian 10-digit formats `+91 XXXXXXXXXX`. Validates digit count (10 to 13 digits) to prevent date false positives (e.g., `2019-2023`).
- **Social Profiles**: Canonicalizes LinkedIn (`linkedin.com/in/<username>`) and GitHub (`github.com/<username>`) handles and URLs.
- **Portfolios**: Discovers custom domain portfolio URLs while filtering out standard third-party services.

### 3.4 Skills Extraction (1,500+ Token Ontology)
- **Gazetteer Matching**: Employs a pre-compiled JSON ontology of over 1,500 industry skills categorized into 7 domains: *Programming Languages, Frameworks & Libraries, Cloud & DevOps, Databases & Storage, AI/ML/Data Science, Tools & Methodologies, Soft Skills*.
- **Symbol & Boundary Safety**: Custom negative lookaround regexes ensure symbols like `C++`, `C#`, `.NET`, `.NET Core`, `Node.js`, and `CI/CD` match accurately without colliding with single letters like `C` or `.`.
- **Longest Phrase First**: Matches longer multi-word skills (e.g., `Natural Language Processing` or `React Native`) before component sub-tokens (`React`).

### 3.5 Education Extraction
- **Degree Taxonomy**: Matches full and abbreviated degrees: `B.Tech`, `B.E.`, `B.S.`, `B.Sc`, `M.Tech`, `M.S.`, `Ph.D.`, `MBA`, `BCA`, `MCA`, etc.
- **Institution Recognition**: Matches university patterns including `University of ...`, `... Institute of Technology`, `... College`, `... Academy`, and top institutes (`IIT`, `NIT`, `Stanford`, `MIT`, `Berkeley`).
- **Dates & GPA**: Temporal regex captures graduation year ranges (`2018 - 2022`) and academic scores (`GPA: 3.9/4.0`, `CGPA: 8.9/10`, `85%`).

### 3.6 Work Experience Extraction
- **Timeline Segmentation**: Identifies job transitions using temporal boundaries (`Month Year - Month Year / Present`).
- **Title Ranking**: Prioritizes multi-word specific titles (`Senior Full-Stack Developer`, `Lead Data Scientist`, `Software Engineering Intern`) over generic nouns (`Developer`, `Intern`).
- **Company & Location Disambiguation**: Extracts organizational names via structural delimiters (`at`, `@`, `|`, `(City, Country)`).
- **Bullet Point Parsing**: Extracts and trims individual responsibility bullets.

---

## 4. Key Assumptions

1. **Digital Document Format**: Input resumes are digital PDFs or DOCX files containing selectable text (not scanned images/bitmaps).
2. **Language**: Resumes are written in English.
3. **Layout Conventions**: Candidate contact details and full name appear in the top 20% of the first page (header region).
4. **Dates**: Standard Gregorian calendar notations (e.g., `Jan 2021`, `2018-2022`, `06/2020`).

---

## 5. Limitations

1. **Scanned / Image Resumes**: Resumes consisting solely of raster images without embedded text layers require OCR (e.g. Tesseract), which is not bundled by default.
2. **Highly Stylized Non-Linear Graphic Resumes**: Complex multi-layer Canva-style graphic templates where text flow is disjointed may have out-of-order reading sequences.
3. **Novel or Obscure Skills**: Skills not present in the curated taxonomy or not explicitly listed under a `SKILLS` heading may not be captured.
4. **Ambiguous Company Names**: Companies with generic English dictionary words as their brand name without explicit `at <Company>` syntax may require additional contextual disambiguation.

---

## 6. Extensibility & Future Improvements

- **Local Embeddings (FastText / SentenceTransformers)**: Use zero-shot semantic similarity to match unseen skill variations without sending data to external APIs.
- **CRF / LayoutLM (Local Neural Layout Model)**: Train a local sequence-labeling model (Conditional Random Field or lightweight local ONNX LayoutLM) on annotated resume tokens for visual bounding-box awareness.
- **Local OCR Ingestion**: Add `pytesseract` or `easyocr` as an automated fallback for scanned image resumes.
