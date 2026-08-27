"""
Generates high quality, realistic sample resumes in both PDF and DOCX formats.
Used for automated testing, sample outputs, and system evaluation.
"""

from pathlib import Path
from reportlab.lib.pagesizes import letter
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, HRFlowable
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib import colors
import docx
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH

SAMPLE_DIR = Path(__file__).parent.parent / "sample_resumes"
SAMPLE_DIR.mkdir(parents=True, exist_ok=True)

# Resume 1: Software Engineer
RESUME_1 = {
    "name": "Aarav Sharma",
    "title": "Senior Full-Stack Software Engineer",
    "email": "aarav.sharma@example.com",
    "phone": "+91 9876543210",
    "linkedin": "https://linkedin.com/in/aarav-sharma-dev",
    "github": "https://github.com/aaravsharma",
    "location": "Bangalore, India",
    "summary": "Experienced Full-Stack Software Engineer with 4+ years of expertise in building scalable web applications, RESTful microservices, and distributed cloud systems using Python, FastAPI, React, and PostgreSQL.",
    "skills": {
        "Languages": "Python, JavaScript, TypeScript, SQL, C++, HTML5, CSS3",
        "Frameworks": "FastAPI, Django, React, Node.js, Express.js, Redux Toolkit, Tailwind CSS",
        "Databases & Cloud": "PostgreSQL, Redis, MongoDB, AWS (EC2, S3, RDS), Docker, Kubernetes",
        "Tools & Methodologies": "Git, GitHub Actions, CI/CD, Jira, Agile, Microservices, Unit Testing, PyTest"
    },
    "experience": [
        {
            "role": "Senior Software Engineer",
            "company": "TechCorp Solutions",
            "location": "Bangalore, India",
            "dates": "Jan 2023 - Present",
            "bullets": [
                "Architected and deployed asynchronous microservices handling 10M+ daily API requests with 99.99% uptime.",
                "Engineered real-time notification engine with Redis Pub/Sub and WebSockets, cutting latency by 45%.",
                "Mentored a team of 6 junior engineers and established automated CI/CD deployment pipelines on AWS."
            ]
        },
        {
            "role": "Software Developer",
            "company": "Nexa Software",
            "location": "Hyderabad, India",
            "dates": "Jun 2022 - Dec 2022",
            "bullets": [
                "Built responsive single-page web applications using React and TypeScript integrated with Django REST framework.",
                "Optimized database queries and added Redis caching, improving response times by 35%."
            ]
        }
    ],
    "education": [
        {
            "degree": "B.Tech in Computer Science and Engineering",
            "institution": "ABC Institute of Technology",
            "dates": "2018 - 2022",
            "score": "CGPA: 8.9/10"
        }
    ]
}

# Resume 2: Data Scientist
RESUME_2 = {
    "name": "Elena Rostova",
    "title": "Lead Data Scientist & Machine Learning Engineer",
    "email": "elena.rostova@datascience.io",
    "phone": "+1 (555) 234-5678",
    "linkedin": "https://linkedin.com/in/elena-rostova-ai",
    "github": "https://github.com/erostova",
    "location": "San Francisco, CA",
    "summary": "Innovative Data Scientist and Machine Learning Specialist with a strong foundation in Natural Language Processing, Deep Learning, statistical modeling, and large-scale data engineering pipelines.",
    "skills": {
        "Core Skills": "Machine Learning, Deep Learning, Natural Language Processing, Computer Vision, Data Science",
        "ML Frameworks": "PyTorch, TensorFlow, Scikit-Learn, Hugging Face, Transformers, OpenCV, spaCy, NLTK",
        "Data Engineering": "Pandas, NumPy, Apache Spark, PySpark, SQL, Apache Kafka, Airflow, MLflow",
        "Cloud & Tools": "AWS, Docker, Git, Tableau, Matplotlib, Seaborn, Jupyter, PyTest"
    },
    "experience": [
        {
            "role": "Lead Data Scientist",
            "company": "DeepScale AI",
            "location": "San Francisco, CA",
            "dates": "Aug 2023 - Present",
            "bullets": [
                "Led design and production deployment of transformer-based NLP classification models with 94.2% F1-score.",
                "Built end-to-end data pipeline processing 500GB daily unstructured telemetry data using PySpark and MLflow.",
                "Supervised model monitoring and automated retraining pipelines on AWS Sagemaker."
            ]
        },
        {
            "role": "Machine Learning Engineer Intern",
            "company": "BioHealth Analytics",
            "location": "Boston, MA",
            "dates": "May 2022 - Aug 2022",
            "bullets": [
                "Developed computer vision convolutional neural networks for medical imaging anomaly detection.",
                "Published research findings in clinical informatics symposium."
            ]
        }
    ],
    "education": [
        {
            "degree": "M.S. in Data Science",
            "institution": "Stanford University",
            "dates": "2021 - 2023",
            "score": "GPA: 3.9/4.0"
        },
        {
            "degree": "B.S. in Mathematics",
            "institution": "University of California Berkeley",
            "dates": "2017 - 2021",
            "score": "GPA: 3.85/4.0"
        }
    ]
}

# Resume 3: DevOps Engineer
RESUME_3 = {
    "name": "David K. Miller",
    "title": "DevOps & Cloud Infrastructure Engineer",
    "email": "david.miller@cloudops.net",
    "phone": "+44 7911 123456",
    "linkedin": "https://linkedin.com/in/david-miller-cloud",
    "github": "https://github.com/davidkmiller",
    "location": "London, UK",
    "summary": "DevOps Engineer specializing in Cloud Automation, Kubernetes orchestration, Infrastructure as Code, CI/CD pipeline automation, and multi-cloud reliability.",
    "skills": {
        "Cloud Platforms": "AWS, Azure, Google Cloud Platform (GCP)",
        "DevOps & IaC": "Terraform, Ansible, Docker, Kubernetes, Helm, ArgoCD, Jenkins, GitLab CI/CD",
        "Monitoring & Ops": "Prometheus, Grafana, ELK Stack, Datadog, Linux, Ubuntu, Bash, Shell scripting",
        "Languages": "Python, Go, Golang, SQL, YAML, JSON"
    },
    "experience": [
        {
            "role": "Senior Cloud Architect",
            "company": "CloudNova Global",
            "location": "London, UK",
            "dates": "Feb 2021 - Present",
            "bullets": [
                "Managed multi-region Kubernetes clusters across AWS and Azure supporting 50+ microservices.",
                "Automated zero-downtime canary deployment pipelines with GitLab CI and ArgoCD.",
                "Reduced monthly cloud infrastructure expenditures by 28% through autoscaling optimization."
            ]
        },
        {
            "role": "Systems Administrator",
            "company": "Datasync Corp",
            "location": "Manchester, UK",
            "dates": "Jul 2020 - Jan 2021",
            "bullets": [
                "Maintained Linux server fleets and configured automated daily backups with Ansible.",
                "Set up Prometheus and Grafana alerts for server health metrics."
            ]
        }
    ],
    "education": [
        {
            "degree": "B.S. in Information Technology",
            "institution": "University of London",
            "dates": "2016 - 2020",
            "score": "First Class Honours"
        }
    ]
}


def build_pdf(resume_data, output_path: Path):
    """Builds clean professional PDF resume using ReportLab."""
    doc = SimpleDocTemplate(
        str(output_path),
        pagesize=letter,
        leftMargin=36,
        rightMargin=36,
        topMargin=36,
        bottomMargin=36
    )

    styles = getSampleStyleSheet()
    
    title_style = ParagraphStyle(
        'ResumeTitle',
        parent=styles['Heading1'],
        fontSize=20,
        leading=24,
        textColor=colors.HexColor("#1A202C"),
        spaceAfter=2
    )
    
    sub_style = ParagraphStyle(
        'ResumeSub',
        parent=styles['Normal'],
        fontSize=9,
        leading=12,
        textColor=colors.HexColor("#4A5568"),
        spaceAfter=8
    )

    section_heading = ParagraphStyle(
        'SectionHeading',
        parent=styles['Heading2'],
        fontSize=12,
        leading=15,
        textColor=colors.HexColor("#2B6CB0"),
        spaceBefore=10,
        spaceAfter=4
    )

    body_style = ParagraphStyle(
        'ResumeBody',
        parent=styles['Normal'],
        fontSize=9.5,
        leading=13,
        textColor=colors.HexColor("#2D3748")
    )

    bold_body = ParagraphStyle(
        'ResumeBoldBody',
        parent=body_style,
        fontName='Helvetica-Bold'
    )

    bullet_style = ParagraphStyle(
        'ResumeBullet',
        parent=body_style,
        leftIndent=14,
        firstLineIndent=-10,
        spaceAfter=2
    )

    story = []

    # Header
    story.append(Paragraph(resume_data['name'], title_style))
    contact_line = f"{resume_data['email']} | {resume_data['phone']} | {resume_data['location']}"
    links_line = f"{resume_data['linkedin']} | {resume_data['github']}"
    story.append(Paragraph(f"{contact_line}<br/>{links_line}", sub_style))
    story.append(HRFlowable(width="100%", thickness=1, color=colors.HexColor("#CBD5E0"), spaceAfter=8))

    # Summary
    story.append(Paragraph("PROFESSIONAL SUMMARY", section_heading))
    story.append(Paragraph(resume_data['summary'], body_style))
    story.append(Spacer(1, 4))

    # Skills
    story.append(Paragraph("TECHNICAL SKILLS", section_heading))
    for category, skill_str in resume_data['skills'].items():
        story.append(Paragraph(f"<b>{category}:</b> {skill_str}", body_style))
    story.append(Spacer(1, 4))

    # Experience
    story.append(Paragraph("WORK EXPERIENCE", section_heading))
    for exp in resume_data['experience']:
        header_text = f"<b>{exp['role']}</b> | {exp['company']} ({exp['location']}) &nbsp;&nbsp;&nbsp;&nbsp; <i>{exp['dates']}</i>"
        story.append(Paragraph(header_text, body_style))
        for bullet in exp['bullets']:
            story.append(Paragraph(f"• {bullet}", bullet_style))
        story.append(Spacer(1, 3))

    # Education
    story.append(Paragraph("EDUCATION", section_heading))
    for edu in resume_data['education']:
        edu_text = f"<b>{edu['degree']}</b> | {edu['institution']} &nbsp;&nbsp;&nbsp;&nbsp; <i>{edu['dates']}</i> ({edu['score']})"
        story.append(Paragraph(edu_text, body_style))

    doc.build(story)


def build_docx(resume_data, output_path: Path):
    """Builds clean professional DOCX resume using python-docx."""
    doc = docx.Document()

    # Margins
    for section in doc.sections:
        section.top_margin = Inches(0.5)
        section.bottom_margin = Inches(0.5)
        section.left_margin = Inches(0.5)
        section.right_margin = Inches(0.5)

    # Name
    p_name = doc.add_paragraph()
    r_name = p_name.add_run(resume_data['name'])
    r_name.font.size = Pt(20)
    r_name.font.bold = True
    r_name.font.color.rgb = RGBColor(26, 32, 44)
    p_name.paragraph_format.space_after = Pt(2)

    # Contacts
    p_contact = doc.add_paragraph()
    p_contact.add_run(f"{resume_data['email']}  |  {resume_data['phone']}  |  {resume_data['location']}\n")
    p_contact.add_run(f"{resume_data['linkedin']}  |  {resume_data['github']}")
    p_contact.paragraph_format.space_after = Pt(8)

    # Summary
    doc.add_heading("PROFESSIONAL SUMMARY", level=2)
    p_sum = doc.add_paragraph(resume_data['summary'])
    p_sum.paragraph_format.space_after = Pt(6)

    # Technical Skills
    doc.add_heading("TECHNICAL SKILLS", level=2)
    for cat, skills_str in resume_data['skills'].items():
        p_sk = doc.add_paragraph()
        r_cat = p_sk.add_run(f"{cat}: ")
        r_cat.bold = True
        p_sk.add_run(skills_str)
        p_sk.paragraph_format.space_after = Pt(2)

    # Work Experience
    doc.add_heading("WORK EXPERIENCE", level=2)
    for exp in resume_data['experience']:
        p_exp = doc.add_paragraph()
        r_role = p_exp.add_run(f"{exp['role']} at {exp['company']}")
        r_role.bold = True
        p_exp.add_run(f" ({exp['location']})  —  {exp['dates']}")
        p_exp.paragraph_format.space_after = Pt(2)
        for bullet in exp['bullets']:
            p_b = doc.add_paragraph(bullet, style='List Bullet')
            p_b.paragraph_format.space_after = Pt(2)

    # Education
    doc.add_heading("EDUCATION", level=2)
    for edu in resume_data['education']:
        p_edu = doc.add_paragraph()
        r_deg = p_edu.add_run(f"{edu['degree']}")
        r_deg.bold = True
        p_edu.add_run(f"  |  {edu['institution']}  ({edu['dates']})  —  {edu['score']}")
        p_edu.paragraph_format.space_after = Pt(2)

    doc.save(str(output_path))


def generate_all():
    print("Generating sample resumes in PDF and DOCX formats...")
    
    # Resume 1
    build_pdf(RESUME_1, SAMPLE_DIR / "sample_resume_1_software_engineer.pdf")
    build_docx(RESUME_1, SAMPLE_DIR / "sample_resume_1_software_engineer.docx")
    print("[OK] Created sample_resume_1_software_engineer (.pdf & .docx)")

    # Resume 2
    build_pdf(RESUME_2, SAMPLE_DIR / "sample_resume_2_data_scientist.pdf")
    build_docx(RESUME_2, SAMPLE_DIR / "sample_resume_2_data_scientist.docx")
    print("[OK] Created sample_resume_2_data_scientist (.pdf & .docx)")

    # Resume 3
    build_pdf(RESUME_3, SAMPLE_DIR / "sample_resume_3_devops_engineer.pdf")
    build_docx(RESUME_3, SAMPLE_DIR / "sample_resume_3_devops_engineer.docx")
    print("[OK] Created sample_resume_3_devops_engineer (.pdf & .docx)")


if __name__ == "__main__":
    generate_all()
