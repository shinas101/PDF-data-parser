"""
FastAPI Web Application and API Documentation for Resume Information Extraction.
Provides REST API endpoints, a minimalist dark JSON-focused parser UI, and matching documentation.
"""

import os
import shutil
import tempfile
from pathlib import Path
from typing import Optional

from fastapi import FastAPI, File, UploadFile, HTTPException
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.middleware.cors import CORSMiddleware

from src.parser import ResumeParser
from src.models import ResumeData

app = FastAPI(
    title="Resume Parser API",
    description="Deterministic rule-based NLP engine for extracting structured data from PDF & DOCX resumes.",
    version="1.1.0",
    docs_url=None,  # Custom dark theme docs served at /docs
    redoc_url=None
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.middleware("http")
async def normalize_vercel_paths(request, call_next):
    """Normalizes path for Vercel serverless execution."""
    matched_path = (
        request.headers.get("x-matched-path")
        or request.headers.get("x-forwarded-uri")
        or request.headers.get("x-invoke-path")
    )
    if matched_path:
        path = matched_path.split("?")[0]
        request.scope["path"] = path
    else:
        path = request.scope.get("path", "")

    for prefix in ["/api/index.py", "/api/index"]:
        if path == prefix or path == f"{prefix}/":
            request.scope["path"] = "/"
            break
        elif path.startswith(f"{prefix}/"):
            subpath = path[len(prefix):]
            request.scope["path"] = subpath if subpath.startswith("/") else f"/{subpath}"
            break
    return await call_next(request)


parser = ResumeParser()
SAMPLE_DIR = Path(__file__).parent.parent.parent / "sample_resumes"


@app.get("/", response_class=HTMLResponse)
@app.get("/api", response_class=HTMLResponse)
@app.get("/api/index", response_class=HTMLResponse)
@app.get("/api/index.py", response_class=HTMLResponse)
async def serve_ui():
    """Serves the minimalist high-contrast dark parser with direct JSON output."""
    html_content = """<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Resume Parser</title>
    <link rel="preconnect" href="https://fonts.googleapis.com">
    <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
    <link href="https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800&family=JetBrains+Mono:wght@400;500;600&display=swap" rel="stylesheet">
    <style>
        :root {
            --bg-body: #000000;
            --bg-card: #000000;
            --bg-input: #09090b;
            --bg-input-hover: #121215;
            --border-color: #27272a;
            --text-primary: #ffffff;
            --text-secondary: #888888;
            --text-muted: #52525b;
            --btn-bg: #6e6e73;
            --btn-ready: #ffffff;
        }

        * {
            box-sizing: border-box;
            margin: 0;
            padding: 0;
        }

        body {
            font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif;
            background-color: var(--bg-body);
            color: var(--text-primary);
            min-height: 100vh;
            display: flex;
            flex-direction: column;
            justify-content: space-between;
            -webkit-font-smoothing: antialiased;
            -moz-osx-font-smoothing: grayscale;
        }

        main {
            flex: 1;
            max-width: 680px;
            width: 100%;
            margin: 0 auto;
            padding: 4rem 1.5rem 2rem 1.5rem;
            display: flex;
            flex-direction: column;
            align-items: center;
        }

        /* Hero Central Card (Exact Reference Design DNA) */
        .hero-card {
            width: 100%;
            border: 1px solid var(--border-color);
            background: var(--bg-card);
            padding: 2.5rem;
            margin-bottom: 1.5rem;
            box-shadow: 0 4px 24px rgba(0, 0, 0, 0.8);
        }

        .hero-card-header {
            display: flex;
            align-items: center;
            justify-content: center;
            margin-bottom: 2rem;
        }

        .hero-card-title {
            font-size: 1.75rem;
            font-weight: 700;
            letter-spacing: -0.03em;
            color: #ffffff;
        }

        .form-group {
            margin-bottom: 1.25rem;
        }

        .form-label {
            display: block;
            font-size: 0.7rem;
            font-weight: 600;
            text-transform: uppercase;
            letter-spacing: 0.08em;
            color: var(--text-secondary);
            margin-bottom: 0.5rem;
        }

        .dropzone {
            border: 1px solid var(--border-color);
            background: var(--bg-input);
            padding: 1.25rem 1rem;
            text-align: center;
            cursor: pointer;
            transition: border-color 0.15s ease, background 0.15s ease;
            font-size: 0.85rem;
            color: var(--text-secondary);
            display: flex;
            flex-direction: column;
            align-items: center;
            justify-content: center;
            gap: 0.35rem;
        }

        .dropzone:hover, .dropzone.dragover {
            border-color: #71717a;
            background: var(--bg-input-hover);
            color: #ffffff;
        }

        .dropzone-file-name {
            color: #ffffff;
            font-weight: 600;
            font-family: 'JetBrains Mono', monospace;
            font-size: 0.8rem;
            word-break: break-all;
        }

        .file-input {
            display: none;
        }

        .option-toggle {
            display: flex;
            align-items: center;
            gap: 0.5rem;
            font-size: 0.8rem;
            color: var(--text-secondary);
            margin-bottom: 1.25rem;
            cursor: pointer;
            user-select: none;
        }

        .option-toggle:hover {
            color: #ffffff;
        }

        .option-checkbox {
            appearance: none;
            width: 14px;
            height: 14px;
            border: 1px solid var(--border-color);
            background: transparent;
            border-radius: 2px;
            cursor: pointer;
            position: relative;
        }

        .option-checkbox:checked {
            background: #ffffff;
            border-color: #ffffff;
        }

        .option-checkbox:checked::after {
            content: '✓';
            position: absolute;
            top: -2px;
            left: 2px;
            font-size: 10px;
            color: #000000;
            font-weight: bold;
        }

        .btn-primary {
            width: 100%;
            background: var(--btn-bg);
            color: #ffffff;
            border: none;
            padding: 0.85rem 1rem;
            font-size: 0.95rem;
            font-weight: 600;
            letter-spacing: -0.01em;
            cursor: pointer;
            display: flex;
            align-items: center;
            justify-content: center;
            gap: 0.5rem;
            transition: background 0.15s ease, color 0.15s ease;
        }

        .btn-primary.active-ready {
            background: var(--btn-ready);
            color: #000000;
        }

        .btn-primary:hover {
            background: #ffffff;
            color: #000000;
        }

        .spinner {
            display: none;
            width: 22px;
            height: 22px;
            border: 2px solid #27272a;
            border-top-color: #ffffff;
            border-radius: 50%;
            animation: spin 0.6s linear infinite;
            margin: 1rem auto;
        }

        @keyframes spin {
            to { transform: rotate(360deg); }
        }

        .hero-card-footer {
            margin-top: 1.5rem;
            padding-top: 1.25rem;
            border-top: 1px solid #18181b;
            text-align: center;
            font-size: 0.72rem;
            color: var(--text-muted);
            letter-spacing: 0.02em;
        }

        /* Quick Samples Bar */
        .samples-bar {
            width: 100%;
            display: flex;
            align-items: center;
            justify-content: center;
            gap: 0.5rem;
            margin-bottom: 2rem;
            flex-wrap: wrap;
        }

        .samples-bar-label {
            font-size: 0.72rem;
            color: var(--text-muted);
            text-transform: uppercase;
            letter-spacing: 0.05em;
            font-weight: 600;
        }

        .sample-pill {
            background: transparent;
            border: 1px solid var(--border-color);
            color: var(--text-secondary);
            padding: 0.35rem 0.75rem;
            font-size: 0.75rem;
            cursor: pointer;
            transition: all 0.15s ease;
            font-family: inherit;
        }

        .sample-pill:hover {
            border-color: #ffffff;
            color: #ffffff;
            background: #121215;
        }

        /* Direct Clean JSON Results Box */
        .results-box {
            width: 100%;
            border: 1px solid var(--border-color);
            background: #000000;
            padding: 1.5rem;
            margin-top: 0.5rem;
            margin-bottom: 2rem;
        }

        .results-top {
            display: flex;
            justify-content: space-between;
            align-items: center;
            border-bottom: 1px solid var(--border-color);
            padding-bottom: 0.85rem;
            margin-bottom: 1rem;
        }

        .results-title {
            font-size: 0.85rem;
            font-weight: 600;
            letter-spacing: -0.01em;
            display: flex;
            align-items: center;
            gap: 0.4rem;
            color: #ffffff;
        }

        .btn-group {
            display: flex;
            gap: 0.5rem;
        }

        .btn-sm {
            background: transparent;
            border: 1px solid var(--border-color);
            color: var(--text-secondary);
            padding: 0.3rem 0.65rem;
            font-size: 0.72rem;
            cursor: pointer;
            font-weight: 500;
            transition: all 0.15s ease;
        }

        .btn-sm:hover {
            border-color: #ffffff;
            color: #ffffff;
        }

        .json-code {
            background: #050505;
            border: 1px solid #18181b;
            padding: 1.25rem;
            font-family: 'JetBrains Mono', monospace;
            font-size: 0.8rem;
            color: #e4e4e7;
            max-height: 520px;
            overflow-y: auto;
            white-space: pre-wrap;
            word-break: break-all;
            line-height: 1.5;
        }

        /* Footer (Exact Reference Layout) */
        footer {
            border-top: 1px solid var(--border-color);
            padding: 1.5rem 2.5rem;
            display: flex;
            justify-content: space-between;
            align-items: center;
            font-size: 0.78rem;
            color: var(--text-muted);
            background: #000000;
        }

        .footer-left {
            display: flex;
            align-items: center;
            gap: 0.35rem;
        }

        .footer-left strong {
            color: #e4e4e7;
        }

        .footer-right {
            display: flex;
            gap: 1.5rem;
        }

        .footer-link {
            color: var(--text-muted);
            text-decoration: none;
            transition: color 0.15s ease;
        }

        .footer-link:hover {
            color: #ffffff;
        }

        @media (max-width: 640px) {
            main {
                padding: 2.5rem 1rem;
            }
            .hero-card {
                padding: 1.5rem;
            }
            footer {
                padding: 1.25rem 1rem;
                flex-direction: column;
                gap: 0.75rem;
                text-align: center;
            }
        }
    </style>
</head>
<body>

<main>
    <!-- Centered Hero Action Card -->
    <div class="hero-card">
        <div class="hero-card-header">
            <h1 class="hero-card-title">Resume Parser</h1>
        </div>

        <div class="form-group">
            <label class="form-label" for="fileInput">Upload Resume File</label>
            <div class="dropzone" id="dropzone">
                <span id="dropzoneIcon">&#128196;</span>
                <span class="dropzone-text" id="dropzoneText">Drop resume (PDF / DOCX) or click to browse</span>
                <input type="file" id="fileInput" class="file-input" accept=".pdf,.docx">
            </div>
        </div>

        <label class="option-toggle">
            <input type="checkbox" id="summaryToggle" class="option-checkbox">
            <span>+ Include Aggregated Career Profile (Optional)</span>
        </label>

        <button class="btn-primary" id="parseBtn" onclick="triggerParse()">
            <span>Parse Resume</span> &rarr;
        </button>

        <div class="spinner" id="spinner"></div>

        <div class="hero-card-footer">
            Deterministic Non-LLM &bull; PDF & DOCX &bull; 1,500+ Skills &bull; Instant JSON
        </div>
    </div>

    <!-- Quick Preloaded Test Samples Bar -->
    <div class="samples-bar">
        <span class="samples-bar-label">Try sample:</span>
        <button class="sample-pill" onclick="loadSample('sample_resume_1_software_engineer.pdf')">
            &#128104;&#8205;&#128187; Software Engineer (PDF)
        </button>
        <button class="sample-pill" onclick="loadSample('sample_resume_2_data_scientist.docx')">
            &#128202; Data Scientist (DOCX)
        </button>
        <button class="sample-pill" onclick="loadSample('sample_resume_3_devops_engineer.pdf')">
            &#9729;&#65039; DevOps Engineer (PDF)
        </button>
    </div>

    <!-- Direct JSON Result Display -->
    <div class="results-box" id="resultsArea" style="display:none;">
        <div class="results-top">
            <div class="results-title">
                Extracted JSON Output
            </div>
            <div class="btn-group">
                <button class="btn-sm" onclick="copyJSON()">Copy JSON</button>
                <button class="btn-sm" onclick="downloadJSON()">Download JSON</button>
            </div>
        </div>
        <pre class="json-code" id="rawJsonBlock"></pre>
    </div>
</main>

<!-- Footer -->
<footer>
    <div class="footer-left">
        &copy; 2026 Resume Parser &bull; Created with &#128156; by <strong>shinas101</strong>
    </div>
    <div class="footer-right">
        <a href="/docs" class="footer-link">Docs</a>
        <a href="/" class="footer-link">App</a>
    </div>
</footer>

<script>
let selectedFile = null;
let currentJsonData = null;

const dropzone = document.getElementById('dropzone');
const fileInput = document.getElementById('fileInput');
const dropzoneText = document.getElementById('dropzoneText');
const parseBtn = document.getElementById('parseBtn');
const spinner = document.getElementById('spinner');
const resultsArea = document.getElementById('resultsArea');
const summaryToggle = document.getElementById('summaryToggle');
const rawJsonBlock = document.getElementById('rawJsonBlock');

dropzone.addEventListener('click', () => fileInput.click());
dropzone.addEventListener('dragover', (e) => { e.preventDefault(); dropzone.classList.add('dragover'); });
dropzone.addEventListener('dragleave', () => dropzone.classList.remove('dragover'));
dropzone.addEventListener('drop', (e) => {
    e.preventDefault();
    dropzone.classList.remove('dragover');
    if (e.dataTransfer.files.length) {
        setFile(e.dataTransfer.files[0]);
    }
});

fileInput.addEventListener('change', () => {
    if (fileInput.files.length) {
        setFile(fileInput.files[0]);
    }
});

function setFile(file) {
    selectedFile = file;
    dropzoneText.innerHTML = `<span class="dropzone-file-name">&#128196; ${file.name}</span> (${(file.size / 1024).toFixed(1)} KB)`;
    parseBtn.classList.add('active-ready');
}

async function triggerParse() {
    if (!selectedFile) {
        alert('Please select or drop a resume file first.');
        return;
    }

    const formData = new FormData();
    formData.append('file', selectedFile);
    showLoading(true);

    try {
        const endpoint = summaryToggle.checked ? '/api/extract/summary' : '/api/extract';
        const res = await fetch(endpoint, { method: 'POST', body: formData });
        if (!res.ok) throw new Error(await res.text());
        
        const data = await res.json();
        renderJSON(data);
        resultsArea.scrollIntoView({ behavior: 'smooth' });
    } catch (err) {
        alert('Extraction failed: ' + err.message);
    } finally {
        showLoading(false);
    }
}

async function loadSample(sampleName) {
    showLoading(true);
    try {
        const endpoint = summaryToggle.checked 
            ? '/api/samples/' + encodeURIComponent(sampleName) + '?format=summary'
            : '/api/samples/' + encodeURIComponent(sampleName);
        const res = await fetch(endpoint);
        if (!res.ok) throw new Error(await res.text());
        const data = await res.json();
        renderJSON(data);
        resultsArea.scrollIntoView({ behavior: 'smooth' });
    } catch (err) {
        alert('Failed to load sample: ' + err.message);
    } finally {
        showLoading(false);
    }
}

function showLoading(isLoading) {
    spinner.style.display = isLoading ? 'block' : 'none';
}

function renderJSON(data) {
    currentJsonData = data;
    rawJsonBlock.innerText = JSON.stringify(data, null, 2);
    resultsArea.style.display = 'block';
}

function copyJSON() {
    if (currentJsonData) {
        navigator.clipboard.writeText(JSON.stringify(currentJsonData, null, 2));
        alert('JSON copied to clipboard.');
    }
}

function downloadJSON() {
    if (!currentJsonData) return;
    const blob = new Blob([JSON.stringify(currentJsonData, null, 2)], { type: 'application/json' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    const fname = (currentJsonData.name ? currentJsonData.name.replace(/\\s+/g, '_') : 'extracted_resume') + '.json';
    a.download = fname;
    a.click();
    URL.revokeObjectURL(url);
}
</script>
</body>
</html>
"""
    return HTMLResponse(content=html_content)


@app.get("/docs", response_class=HTMLResponse)
@app.get("/api/docs", response_class=HTMLResponse)
@app.get("/api/index.py/docs", response_class=HTMLResponse)
async def serve_docs():
    """Serves the interactive dark minimalist API documentation matching the app aesthetic."""
    html_docs = """<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Resume Parser · API Documentation</title>
    <link rel="preconnect" href="https://fonts.googleapis.com">
    <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
    <link href="https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800&family=JetBrains+Mono:wght@400;500;600&display=swap" rel="stylesheet">
    <style>
        :root {
            --bg-body: #000000;
            --bg-card: #000000;
            --border-color: #27272a;
            --text-primary: #ffffff;
            --text-secondary: #888888;
            --text-muted: #52525b;
            --accent-green: #22c55e;
            --accent-blue: #3b82f6;
        }

        * {
            box-sizing: border-box;
            margin: 0;
            padding: 0;
        }

        body {
            font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif;
            background-color: var(--bg-body);
            color: var(--text-primary);
            min-height: 100vh;
            display: flex;
            flex-direction: column;
            justify-content: space-between;
            -webkit-font-smoothing: antialiased;
        }

        main {
            flex: 1;
            max-width: 820px;
            width: 100%;
            margin: 0 auto;
            padding: 3.5rem 1.5rem 2.5rem 1.5rem;
        }

        .docs-header {
            border-bottom: 1px solid var(--border-color);
            padding-bottom: 1.5rem;
            margin-bottom: 2.5rem;
            display: flex;
            justify-content: space-between;
            align-items: center;
        }

        .docs-title {
            font-size: 1.5rem;
            font-weight: 700;
            letter-spacing: -0.03em;
            display: flex;
            align-items: center;
            gap: 0.5rem;
        }

        .btn-back {
            color: var(--text-secondary);
            border: 1px solid var(--border-color);
            padding: 0.4rem 0.8rem;
            font-size: 0.75rem;
            text-decoration: none;
            transition: all 0.15s ease;
        }

        .btn-back:hover {
            border-color: #ffffff;
            color: #ffffff;
        }

        .endpoint-card {
            border: 1px solid var(--border-color);
            background: var(--bg-card);
            padding: 1.75rem;
            margin-bottom: 1.75rem;
        }

        .endpoint-tag {
            display: inline-block;
            font-size: 0.7rem;
            font-weight: 700;
            font-family: 'JetBrains Mono', monospace;
            padding: 2px 6px;
            border-radius: 2px;
            margin-right: 0.5rem;
        }

        .tag-post {
            background: #1e3a8a;
            color: #93c5fd;
            border: 1px solid #3b82f6;
        }

        .tag-get {
            background: #14532d;
            color: #86efac;
            border: 1px solid #22c55e;
        }

        .endpoint-path {
            font-family: 'JetBrains Mono', monospace;
            font-size: 0.95rem;
            font-weight: 600;
            color: #ffffff;
        }

        .endpoint-desc {
            font-size: 0.85rem;
            color: var(--text-secondary);
            margin: 0.75rem 0 1rem 0;
            line-height: 1.45;
        }

        .code-title {
            font-size: 0.68rem;
            font-weight: 600;
            text-transform: uppercase;
            letter-spacing: 0.08em;
            color: var(--text-muted);
            margin-bottom: 0.4rem;
        }

        .code-snippet {
            background: #050505;
            border: 1px solid #18181b;
            padding: 1rem;
            font-family: 'JetBrains Mono', monospace;
            font-size: 0.78rem;
            color: #e4e4e7;
            overflow-x: auto;
            white-space: pre-wrap;
            line-height: 1.45;
            margin-bottom: 1rem;
        }

        footer {
            border-top: 1px solid var(--border-color);
            padding: 1.5rem 2.5rem;
            display: flex;
            justify-content: space-between;
            align-items: center;
            font-size: 0.78rem;
            color: var(--text-muted);
            background: #000000;
        }

        .footer-link {
            color: var(--text-muted);
            text-decoration: none;
        }
        .footer-link:hover { color: #ffffff; }

        @media (max-width: 640px) {
            main { padding: 2rem 1rem; }
            footer { flex-direction: column; gap: 0.75rem; text-align: center; }
        }
    </style>
</head>
<body>

<main>
    <div class="docs-header">
        <div class="docs-title">
            API Documentation
        </div>
        <a href="/" class="btn-back">&larr; Back to App</a>
    </div>

    <!-- Endpoint 1 -->
    <div class="endpoint-card">
        <div>
            <span class="endpoint-tag tag-post">POST</span>
            <span class="endpoint-path">/api/extract</span>
        </div>
        <p class="endpoint-desc">Uploads a PDF or DOCX resume and returns complete structured data (mandatory &amp; bonus fields).</p>
        
        <div class="code-title">Example cURL Request</div>
        <pre class="code-snippet">curl -X POST "http://localhost:8000/api/extract" \
  -H "accept: application/json" \
  -H "Content-Type: multipart/form-data" \
  -F "file=@resume.pdf"</pre>

        <div class="code-title">Sample JSON Response</div>
        <pre class="code-snippet">{
  "name": "Aarav Sharma",
  "email": "aarav.sharma@example.com",
  "phone": "+91 9876543210",
  "linkedin": "https://linkedin.com/in/aarav-sharma-dev",
  "github": "https://github.com/aaravsharma",
  "skills": ["Python", "FastAPI", "React", "PostgreSQL", "Docker", "AWS"],
  "education": [
    {
      "degree": "B.Tech",
      "institution": "Institute Of Technology",
      "field_of_study": "Computer Science and Engineering",
      "end_year": "2020",
      "gpa_or_score": "8.8/10.0"
    }
  ],
  "experience": [
    {
      "title": "Senior Software Engineer",
      "company": "TechCorp Solutions",
      "start_date": "Jan 2022",
      "end_date": "Present",
      "is_current": true,
      "responsibilities": ["Architected microservices with FastAPI..."]
    }
  ],
  "total_experience_years": 4.1
}</pre>
    </div>

    <!-- Endpoint 2 -->
    <div class="endpoint-card">
        <div>
            <span class="endpoint-tag tag-post">POST</span>
            <span class="endpoint-path">/api/extract/summary</span>
        </div>
        <p class="endpoint-desc">Uploads a resume and returns the aggregated career summary dictionary.</p>

        <div class="code-title">Sample JSON Response</div>
        <pre class="code-snippet">{
  "name": "Aarav Sharma",
  "email": "aarav.sharma@example.com",
  "phone": "+91 9876543210",
  "total_exp": 4.1,
  "university": ["Institute Of Technology"],
  "designition": ["Senior Software Engineer", "Software Developer"],
  "degree": ["B.Tech"],
  "skills": ["Python", "FastAPI", "React", "PostgreSQL", "Docker", "AWS"],
  "Companies worked at": ["TechCorp Solutions", "Nexa Software"]
}</pre>
    </div>

    <!-- Endpoint 3 -->
    <div class="endpoint-card">
        <div>
            <span class="endpoint-tag tag-get">GET</span>
            <span class="endpoint-path">/api/samples</span>
        </div>
        <p class="endpoint-desc">Lists all preloaded sample resume files available on the server.</p>
        
        <div class="code-title">Sample JSON Response</div>
        <pre class="code-snippet">[
  "sample_resume_1_software_engineer.pdf",
  "sample_resume_2_data_scientist.docx",
  "sample_resume_3_devops_engineer.pdf"
]</pre>
    </div>
</main>

<footer>
    <div>
        &copy; 2026 Resume Parser &bull; Created with &#128156; by <strong>shinas101</strong>
    </div>
    <div>
        <a href="/" class="footer-link">App</a> &bull;
        <a href="/docs" class="footer-link">Docs</a>
    </div>
</footer>

</body>
</html>
"""
    return HTMLResponse(content=html_docs)


@app.post("/api/extract", response_model=ResumeData)
@app.post("/extract", response_model=ResumeData)
@app.post("/api/index.py/api/extract", response_model=ResumeData)
@app.post("/api/index.py/extract", response_model=ResumeData)
@app.post("/api/index/api/extract", response_model=ResumeData)
@app.post("/api/index/extract", response_model=ResumeData)
async def extract_resume(file: UploadFile = File(...)):
    """Uploads and parses a PDF or DOCX resume file."""
    ext = Path(file.filename).suffix.lower()
    if ext not in [".pdf", ".docx", ".doc"]:
        raise HTTPException(status_code=400, detail="Only .pdf and .docx files are supported.")

    with tempfile.NamedTemporaryFile(delete=False, suffix=ext) as temp_file:
        shutil.copyfileobj(file.file, temp_file)
        temp_path = Path(temp_file.name)

    try:
        data = parser.parse(temp_path)
        data.metadata["original_filename"] = file.filename
        return data
    finally:
        if temp_path.exists():
            os.unlink(temp_path)


@app.post("/api/extract/summary")
@app.post("/extract/summary")
@app.post("/api/index.py/api/extract/summary")
@app.post("/api/index.py/extract/summary")
@app.post("/api/index/api/extract/summary")
@app.post("/api/index/extract/summary")
async def extract_resume_summary(file: UploadFile = File(...)):
    """Uploads and parses resume, returning aggregated profile summary dictionary."""
    ext = Path(file.filename).suffix.lower()
    if ext not in [".pdf", ".docx", ".doc"]:
        raise HTTPException(status_code=400, detail="Only .pdf and .docx files are supported.")

    with tempfile.NamedTemporaryFile(delete=False, suffix=ext) as temp_file:
        shutil.copyfileobj(file.file, temp_file)
        temp_path = Path(temp_file.name)

    try:
        data = parser.parse(temp_path)
        return JSONResponse(content=data.to_summary_dict())
    finally:
        if temp_path.exists():
            os.unlink(temp_path)


@app.get("/api/samples")
@app.get("/samples")
@app.get("/api/index.py/api/samples")
@app.get("/api/index.py/samples")
@app.get("/api/index/api/samples")
@app.get("/api/index/samples")
async def list_samples():
    """Lists available preloaded sample resumes."""
    if not SAMPLE_DIR.exists():
        return []
    samples = [f.name for f in SAMPLE_DIR.glob("*.*") if f.suffix.lower() in [".pdf", ".docx"]]
    return samples


@app.get("/api/samples/{sample_name}")
@app.get("/samples/{sample_name}")
@app.get("/api/index.py/api/samples/{sample_name}")
@app.get("/api/index.py/samples/{sample_name}")
@app.get("/api/index/api/samples/{sample_name}")
@app.get("/api/index/samples/{sample_name}")
async def parse_sample(sample_name: str, format: Optional[str] = None):
    """Parses a preloaded sample resume."""
    sample_path = SAMPLE_DIR / sample_name
    if not sample_path.exists():
        raise HTTPException(status_code=404, detail=f"Sample '{sample_name}' not found.")
    data = parser.parse(sample_path)
    if format == "summary":
        return JSONResponse(content=data.to_summary_dict())
    return data
