#!/usr/bin/env python3
"""
Generate ResumeClaw Project Documentation (DOCX)
"""

import os
from datetime import datetime
from docx import Document
from docx.shared import Inches, Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn

OUTPUT_DIR = os.path.expanduser("~/resume_claw/output")
os.makedirs(OUTPUT_DIR, exist_ok=True)

def set_cell_shading(cell, color_hex):
    shading = cell._element.get_or_add_tcPr()
    shd = shading.makeelement(qn('w:shd'), {
        qn('w:val'): 'clear',
        qn('w:color'): 'auto',
        qn('w:fill'): color_hex,
    })
    shading.append(shd)

def add_styled_heading(doc, text, level=1):
    h = doc.add_heading(text, level=level)
    for run in h.runs:
        run.font.color.rgb = RGBColor(0x1A, 0x56, 0xDB)
    return h

def add_table_row(table, cells, header=False):
    row = table.add_row()
    for i, text in enumerate(cells):
        cell = row.cells[i]
        p = cell.paragraphs[0]
        run = p.add_run(str(text))
        run.font.size = Pt(10)
        if header:
            run.bold = True
            run.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)
            set_cell_shading(cell, "1A56DB")
        else:
            run.font.color.rgb = RGBColor(0x33, 0x33, 0x33)
    return row

def build_doc():
    doc = Document()

    # --- Page margins ---
    for section in doc.sections:
        section.top_margin = Cm(2)
        section.bottom_margin = Cm(2)
        section.left_margin = Cm(2.5)
        section.right_margin = Cm(2.5)

    # --- Title Page ---
    for _ in range(6):
        doc.add_paragraph("")

    title = doc.add_paragraph()
    title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = title.add_run("ResumeClaw")
    run.font.size = Pt(42)
    run.font.color.rgb = RGBColor(0x1A, 0x56, 0xDB)
    run.bold = True

    subtitle = doc.add_paragraph()
    subtitle.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = subtitle.add_run("AI-Powered Career Assistant")
    run.font.size = Pt(20)
    run.font.color.rgb = RGBColor(0x66, 0x66, 0x66)

    tagline = doc.add_paragraph()
    tagline.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = tagline.add_run("Built on OpenClaw Agent Framework")
    run.font.size = Pt(14)
    run.font.color.rgb = RGBColor(0x99, 0x99, 0x99)

    doc.add_paragraph("")
    doc.add_paragraph("")

    info = doc.add_paragraph()
    info.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = info.add_run(f"Project Documentation v1.0\n{datetime.now().strftime('%Y-%m-%d')}")
    run.font.size = Pt(12)
    run.font.color.rgb = RGBColor(0x66, 0x66, 0x66)

    doc.add_page_break()

    # --- Table of Contents (manual) ---
    add_styled_heading(doc, "Table of Contents", level=1)
    toc_items = [
        "1. Project Overview",
        "2. System Architecture",
        "3. Core Components",
        "   3.1 Skills (Agent Capabilities)",
        "   3.2 MCP Server (Job Search)",
        "   3.3 Lark Integration",
        "4. Feature Details",
        "   4.1 Resume Writer",
        "   4.2 Job Search & Match",
        "   4.3 Auto Job Application",
        "5. Technology Stack",
        "6. Setup & Deployment",
        "7. User Guide",
        "8. Security & Safety",
        "9. Future Roadmap",
    ]
    for item in toc_items:
        p = doc.add_paragraph(item)
        p.paragraph_format.space_after = Pt(2)
        p.paragraph_format.space_before = Pt(2)
        for run in p.runs:
            run.font.size = Pt(11)

    doc.add_page_break()

    # ============================================================
    # 1. Project Overview
    # ============================================================
    add_styled_heading(doc, "1. Project Overview", level=1)

    doc.add_paragraph(
        "ResumeClaw (bot name: Claw) is an AI-powered career assistant built on the OpenClaw "
        "open-source agent framework. It provides an end-to-end career workflow — from resume "
        "writing to job searching, matching, and automated application submission — all accessible "
        "through a Lark (international) chat interface on mobile."
    )

    add_styled_heading(doc, "Problem Statement", level=2)
    doc.add_paragraph(
        "Job seekers face repetitive, time-consuming tasks: writing tailored resumes, searching "
        "multiple job boards, evaluating which positions match their profile, and filling out "
        "application forms one by one. ResumeClaw automates this entire pipeline using AI agents."
    )

    add_styled_heading(doc, "Key Features", level=2)
    features = [
        ("Conversational Resume Builder", "Step-by-step guided resume creation with 3 professional templates (Modern, Minimal, Classic). Exports to DOCX/HTML/PDF and opens in WPS Office."),
        ("Multi-Platform Job Search", "Searches LinkedIn, Indeed, Google Jobs, and JobStreet (Malaysia/Singapore/Indonesia/Philippines/Hong Kong) simultaneously via HTTP — no browser required."),
        ("Smart Job Matching", "5-dimension scoring engine: Skills (35%), Role (25%), Location (15%), Experience (15%), Salary (10%). Ranks and recommends the best matches."),
        ("Automated Job Application", "Uses peekaboo (macOS UI automation) to fill and submit applications on JobStreet, LinkedIn, Indeed, and company career pages. Works with any browser (Safari, Chrome, etc.)."),
        ("Mobile Access via Lark", "Full functionality accessible through Lark International chat on mobile. WebSocket-based real-time connection."),
        ("Application Tracker", "Logs every application with status tracking, exportable reports."),
    ]
    for title_text, desc in features:
        p = doc.add_paragraph()
        run = p.add_run(f"{title_text}: ")
        run.bold = True
        run.font.size = Pt(10.5)
        run = p.add_run(desc)
        run.font.size = Pt(10.5)

    doc.add_page_break()

    # ============================================================
    # 2. System Architecture
    # ============================================================
    add_styled_heading(doc, "2. System Architecture", level=1)

    doc.add_paragraph(
        "ResumeClaw follows a modular agent architecture built on OpenClaw's skill + MCP pattern:"
    )

    # Architecture diagram as text
    arch_text = """
┌─────────────────────────────────────────────────────┐
│                    User (Mobile)                     │
│                   Lark Chat App                      │
└──────────────────────┬──────────────────────────────┘
                       │ WebSocket
                       ▼
┌─────────────────────────────────────────────────────┐
│              OpenClaw Gateway (:18789)                │
│     ┌─────────────────────────────────────────┐     │
│     │           Claw Agent (GPT-5)            │     │
│     │         SOUL.md + TOOLS.md              │     │
│     └────┬──────────┬──────────┬──────────────┘     │
│          │          │          │                      │
│     ┌────▼───┐ ┌────▼───┐ ┌───▼────┐               │
│     │Resume  │ │  Job   │ │  Job   │               │
│     │Writer  │ │Matcher │ │Applier │  ← Skills      │
│     │Skill   │ │ Skill  │ │ Skill  │               │
│     └────┬───┘ └────┬───┘ └───┬────┘               │
│          │          │         │                      │
│     python3    python3    peekaboo                   │
│     (DOCX)    (scoring)  (UI auto)                  │
└──────────────────────┬──────────────────────────────┘
                       │ stdio (MCP)
                       ▼
┌─────────────────────────────────────────────────────┐
│          Job Search MCP Server (Node.js)             │
│   search_jobs │ get_job_details │ search_salary      │
│   LinkedIn · Indeed · Google Jobs · JobStreet        │
│              (all via HTTP fetch)                     │
└─────────────────────────────────────────────────────┘
"""
    p = doc.add_paragraph()
    run = p.add_run(arch_text.strip())
    run.font.size = Pt(8)
    run.font.name = "Courier New"

    add_styled_heading(doc, "Data Flow", level=2)
    steps = [
        "User sends message via Lark → OpenClaw Gateway receives via WebSocket",
        "Gateway routes to Claw Agent (GPT-5 LLM via xinghuapi.com)",
        "Agent reads SOUL.md for identity, loads relevant skill based on intent",
        "For job search: Agent calls MCP server tools via mcporter (stdio transport)",
        "MCP server fetches job data from platforms via HTTP (no browser needed)",
        "For applications: Agent uses peekaboo to automate browser UI (Safari/Chrome)",
        "Results sent back to user via Lark in real-time",
    ]
    for i, step in enumerate(steps, 1):
        doc.add_paragraph(f"{i}. {step}")

    doc.add_page_break()

    # ============================================================
    # 3. Core Components
    # ============================================================
    add_styled_heading(doc, "3. Core Components", level=1)

    add_styled_heading(doc, "3.1 Skills (Agent Capabilities)", level=2)
    doc.add_paragraph(
        "Skills are plug-and-play capability modules defined as SKILL.md files with frontmatter metadata. "
        "Each skill provides structured instructions that the LLM agent follows."
    )

    # Skills table
    table = doc.add_table(rows=1, cols=4)
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.style = 'Table Grid'
    hdr = table.rows[0]
    for i, text in enumerate(["Skill Name", "Version", "Description", "Dependencies"]):
        cell = hdr.cells[i]
        p = cell.paragraphs[0]
        run = p.add_run(text)
        run.bold = True
        run.font.size = Pt(9)
        run.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)
        set_cell_shading(cell, "1A56DB")

    skills_data = [
        ("resume-writer", "2.0.0", "Conversational resume builder with 3 templates", "python3, python-docx"),
        ("job-matcher", "1.0.0", "5-dimension job matching and ranking", "python3"),
        ("job-applier", "2.0.0", "Auto-apply via peekaboo UI automation", "peekaboo"),
        ("elder-care-lobster", "1.0.0", "Senior companion (primary identity)", "MCP tools"),
    ]
    for row_data in skills_data:
        row = table.add_row()
        for i, text in enumerate(row_data):
            cell = row.cells[i]
            p = cell.paragraphs[0]
            run = p.add_run(text)
            run.font.size = Pt(9)

    doc.add_paragraph("")

    add_styled_heading(doc, "3.2 MCP Server (Job Search)", level=2)
    doc.add_paragraph(
        "The Job Search MCP Server is a Node.js application that provides 3 tools via the "
        "Model Context Protocol (MCP) over stdio transport. All job searching is done via "
        "HTTP fetch requests — no Chrome or browser dependency."
    )

    # MCP tools table
    table2 = doc.add_table(rows=1, cols=3)
    table2.alignment = WD_TABLE_ALIGNMENT.CENTER
    table2.style = 'Table Grid'
    hdr2 = table2.rows[0]
    for i, text in enumerate(["Tool", "Platforms", "Description"]):
        cell = hdr2.cells[i]
        p = cell.paragraphs[0]
        run = p.add_run(text)
        run.bold = True
        run.font.size = Pt(9)
        run.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)
        set_cell_shading(cell, "1A56DB")

    tools_data = [
        ("search_jobs", "LinkedIn, Indeed, Google Jobs, JobStreet", "Search across all platforms simultaneously"),
        ("get_job_details", "Any URL", "Fetch full job description from any listing URL"),
        ("search_salary", "Glassdoor, Levels.fyi", "Look up salary ranges for a role + location"),
    ]
    for row_data in tools_data:
        row = table2.add_row()
        for i, text in enumerate(row_data):
            cell = row.cells[i]
            p = cell.paragraphs[0]
            run = p.add_run(text)
            run.font.size = Pt(9)

    doc.add_paragraph("")

    add_styled_heading(doc, "3.3 Lark Integration", level=2)
    doc.add_paragraph(
        "ResumeClaw connects to Lark (International) via the Feishu plugin in OpenClaw. "
        "It uses WebSocket long connection mode for real-time bidirectional messaging. "
        "Users can chat with Claw on their mobile phone through the Lark app."
    )

    lark_details = [
        ("Platform", "Lark International (飞书国际版)"),
        ("Connection Mode", "WebSocket (long connection)"),
        ("Bot Name", "Claw"),
        ("App ID", "cli_a93c69a7e3f8de17"),
        ("Pairing", "Required on first use (openclaw pairing approve)"),
    ]
    for label, value in lark_details:
        p = doc.add_paragraph()
        run = p.add_run(f"{label}: ")
        run.bold = True
        run.font.size = Pt(10.5)
        run = p.add_run(value)
        run.font.size = Pt(10.5)

    doc.add_page_break()

    # ============================================================
    # 4. Feature Details
    # ============================================================
    add_styled_heading(doc, "4. Feature Details", level=1)

    add_styled_heading(doc, "4.1 Resume Writer", level=2)
    doc.add_paragraph(
        "The resume writer uses a 4-phase conversational flow to guide users through creating "
        "a professional, ATS-friendly resume:"
    )
    phases = [
        ("Phase 1 — Warm Opening", "Greet the user and ask about target role"),
        ("Phase 2 — Step-by-Step Collection", "One question at a time: name, contact, experience, education, skills"),
        ("Phase 3 — Draft & Review", "Generate resume, show preview, iterate with user feedback"),
        ("Phase 4 — Export & Open", "Export to DOCX/HTML/PDF with chosen template, open in WPS Office"),
    ]
    for phase, desc in phases:
        p = doc.add_paragraph()
        run = p.add_run(f"{phase}: ")
        run.bold = True
        run.font.size = Pt(10.5)
        run = p.add_run(desc)
        run.font.size = Pt(10.5)

    doc.add_paragraph("")
    doc.add_paragraph("Templates Available:")
    templates = ["Modern — Blue accent, clean sidebar layout, skill tags",
                 "Minimal — Elegant, borderless, traditional format",
                 "Classic — Professional, structured with section borders"]
    for t in templates:
        doc.add_paragraph(t, style='List Bullet')

    add_styled_heading(doc, "4.2 Job Search & Match", level=2)
    doc.add_paragraph(
        "The system searches 4 major job platforms simultaneously and uses a 5-dimension "
        "scoring algorithm to rank results:"
    )

    # Scoring table
    table3 = doc.add_table(rows=1, cols=3)
    table3.style = 'Table Grid'
    hdr3 = table3.rows[0]
    for i, text in enumerate(["Dimension", "Weight", "How It's Scored"]):
        cell = hdr3.cells[i]
        p = cell.paragraphs[0]
        run = p.add_run(text)
        run.bold = True
        run.font.size = Pt(9)
        run.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)
        set_cell_shading(cell, "1A56DB")

    scoring = [
        ("Skills Match", "35%", "Keyword overlap between user skills and job requirements"),
        ("Role Match", "25%", "Title similarity and seniority level alignment"),
        ("Location", "15%", "Geographic match or remote work preference"),
        ("Experience", "15%", "Years of experience vs. job requirements"),
        ("Salary", "10%", "Salary range overlap with user expectation"),
    ]
    for row_data in scoring:
        row = table3.add_row()
        for i, text in enumerate(row_data):
            cell = row.cells[i]
            p = cell.paragraphs[0]
            run = p.add_run(text)
            run.font.size = Pt(9)

    doc.add_paragraph("")

    add_styled_heading(doc, "JobStreet Regional Support", level=3)
    regions = [
        ("Malaysia", "jobstreet.com.my"),
        ("Singapore", "jobstreet.com.sg"),
        ("Indonesia", "jobstreet.co.id"),
        ("Philippines", "jobstreet.com.ph"),
        ("Hong Kong", "hk.jobstreet.com"),
    ]
    for country, domain in regions:
        doc.add_paragraph(f"{country} — {domain}", style='List Bullet')

    add_styled_heading(doc, "4.3 Auto Job Application", level=2)
    doc.add_paragraph(
        "The job applier uses peekaboo (macOS UI automation) to fill and submit job applications. "
        "It works with any browser — Safari (default), Chrome, Edge, Arc — eliminating the "
        "previous Chrome CDP dependency."
    )

    doc.add_paragraph("Application Flow:")
    app_steps = [
        "Prepare application data from resume_data.json",
        "Confirm with user before proceeding (show what will be submitted)",
        "Open job URL in browser via peekaboo",
        "See → Click → Type loop: screenshot, identify elements, fill form",
        "Upload resume via file dialog automation",
        "Screenshot every step for transparency",
        "Submit and log application to applications.json",
    ]
    for i, step in enumerate(app_steps, 1):
        doc.add_paragraph(f"{i}. {step}")

    doc.add_paragraph("")
    doc.add_paragraph("Supported Platforms: JobStreet (Quick Apply), LinkedIn (Easy Apply), Indeed, Generic Career Pages")

    doc.add_page_break()

    # ============================================================
    # 5. Technology Stack
    # ============================================================
    add_styled_heading(doc, "5. Technology Stack", level=1)

    table4 = doc.add_table(rows=1, cols=3)
    table4.style = 'Table Grid'
    hdr4 = table4.rows[0]
    for i, text in enumerate(["Component", "Technology", "Purpose"]):
        cell = hdr4.cells[i]
        p = cell.paragraphs[0]
        run = p.add_run(text)
        run.bold = True
        run.font.size = Pt(9)
        run.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)
        set_cell_shading(cell, "1A56DB")

    stack = [
        ("Agent Framework", "OpenClaw v2026.3.8", "Agent orchestration, skill loading, channel management"),
        ("LLM Provider", "GPT-5 via xinghuapi.com", "Natural language understanding and generation"),
        ("MCP Server", "Node.js v22 + @modelcontextprotocol/sdk", "Job search tool provider (stdio transport)"),
        ("MCP Client", "mcporter CLI", "MCP server registration and tool calling"),
        ("Resume Export", "Python 3 + python-docx", "DOCX generation with professional templates"),
        ("UI Automation", "peekaboo CLI", "macOS UI automation for job application"),
        ("Chat Channel", "Lark International (WebSocket)", "Mobile chat interface"),
        ("Resume Editor", "WPS Office", "Opens generated DOCX for user editing"),
        ("Job Matching", "Python 3 (custom scoring)", "5-dimension matching algorithm"),
    ]
    for row_data in stack:
        row = table4.add_row()
        for i, text in enumerate(row_data):
            cell = row.cells[i]
            p = cell.paragraphs[0]
            run = p.add_run(text)
            run.font.size = Pt(9)

    doc.add_page_break()

    # ============================================================
    # 6. Setup & Deployment
    # ============================================================
    add_styled_heading(doc, "6. Setup & Deployment", level=1)

    add_styled_heading(doc, "Prerequisites", level=2)
    prereqs = [
        "macOS (required for peekaboo UI automation)",
        "Node.js v22+ (via nvm)",
        "Python 3 with python-docx",
        "OpenClaw v2026.3.8+",
        "Lark International account with custom app (bot)",
        "WPS Office (optional, for resume editing)",
    ]
    for p_text in prereqs:
        doc.add_paragraph(p_text, style='List Bullet')

    add_styled_heading(doc, "Installation Steps", level=2)
    install_steps = [
        "Install OpenClaw: npm install -g openclaw",
        "Switch to Node v22: nvm use 22",
        "Run onboarding: openclaw onboard",
        "Register MCP server: npx mcporter config add job-search --command node --arg server.js --scope home",
        "Install python-docx: pip3 install python-docx",
        "Configure Lark: openclaw config set channels.feishu.enabled true",
        "Set Lark credentials: configure appId and appSecret in openclaw.json",
        "Start gateway: openclaw gateway --force",
        "Approve pairing: openclaw pairing approve feishu <CODE>",
    ]
    for i, step in enumerate(install_steps, 1):
        doc.add_paragraph(f"{i}. {step}")

    add_styled_heading(doc, "File Structure", level=2)
    structure = """
~/.openclaw/
├── openclaw.json              # Main configuration
├── workspace/
│   ├── SOUL.md                # Agent identity (Claw)
│   ├── TOOLS.md               # MCP tool documentation
│   ├── output/                # Generated files
│   │   ├── resume_*.docx/html/pdf
│   │   ├── resume_data.json
│   │   ├── applications.json
│   │   └── job_matches_*.md
│   ├── skills/
│   │   ├── resume-writer/
│   │   │   ├── SKILL.md
│   │   │   ├── scripts/export_resume.py
│   │   │   └── references/resume-best-practices.md
│   │   ├── job-matcher/
│   │   │   ├── SKILL.md
│   │   │   └── scripts/match_jobs.py
│   │   ├── job-applier/
│   │   │   ├── SKILL.md
│   │   │   └── scripts/log_application.py
│   │   └── elder-care-lobster/
│   │       └── SKILL.md
│   └── job-search-server/
│       ├── server.js           # MCP server (Node.js)
│       └── package.json
"""
    p = doc.add_paragraph()
    run = p.add_run(structure.strip())
    run.font.size = Pt(8.5)
    run.font.name = "Courier New"

    doc.add_page_break()

    # ============================================================
    # 7. User Guide
    # ============================================================
    add_styled_heading(doc, "7. User Guide", level=1)

    add_styled_heading(doc, "Basic Commands (via Lark Chat)", level=2)
    commands = [
        ("\"帮我写简历\"", "Start the resume writing flow"),
        ("\"帮我找工作\"", "Run the full career pipeline: resume → search → match → apply"),
        ("\"帮我投简历\"", "Auto-apply to matched jobs"),
        ("\"在JobStreet找工作\"", "Search specifically on JobStreet"),
        ("\"帮我找Malaysia的工作\"", "Search with location filter"),
        ("\"导出简历\"", "Export resume to DOCX and open in WPS"),
        ("\"查看申请记录\"", "View application history"),
    ]
    for cmd, desc in commands:
        p = doc.add_paragraph()
        run = p.add_run(cmd)
        run.bold = True
        run.font.size = Pt(10.5)
        run = p.add_run(f" — {desc}")
        run.font.size = Pt(10.5)

    add_styled_heading(doc, "Full Career Pipeline", level=2)
    pipeline = [
        "Resume Writer collects your info through conversation",
        "Exports professional resume (DOCX) with your chosen template",
        "Job Search MCP searches LinkedIn + Indeed + Google Jobs + JobStreet",
        "Job Matcher scores and ranks results (top matches highlighted)",
        "You pick which jobs to apply to",
        "Job Applier opens browser, fills forms, submits applications",
        "Application Tracker logs everything for follow-up",
    ]
    for i, step in enumerate(pipeline, 1):
        doc.add_paragraph(f"Step {i}: {step}")

    doc.add_page_break()

    # ============================================================
    # 8. Security & Safety
    # ============================================================
    add_styled_heading(doc, "8. Security & Safety", level=1)

    add_styled_heading(doc, "Application Safety Rules", level=2)
    safety = [
        "Always confirm with user before submitting any application",
        "Never apply to jobs the user hasn't explicitly approved",
        "Never enter payment information",
        "Never accept terms/agreements without showing them to user first",
        "Pause and ask user for unexpected fields (salary, references, visa)",
        "If login required, ask user to log in manually",
        "Screenshot every step for full transparency",
        "Maximum 5 applications per session by default",
    ]
    for s in safety:
        doc.add_paragraph(s, style='List Bullet')

    add_styled_heading(doc, "Gateway Security", level=2)
    gateway_sec = [
        "Token-based authentication for gateway access",
        "Loopback binding (localhost only) — not exposed to network",
        "Pairing approval required for Lark connections",
        "Denied commands: camera, screen recording, contacts, SMS",
    ]
    for g in gateway_sec:
        doc.add_paragraph(g, style='List Bullet')

    add_styled_heading(doc, "Data Privacy", level=2)
    doc.add_paragraph(
        "All data stays local on the user's machine. Resume data, application logs, "
        "and job match reports are stored in ~/.openclaw/workspace/output/. "
        "No data is sent to third-party services except the configured LLM provider "
        "(xinghuapi.com) and job board websites during search."
    )

    doc.add_page_break()

    # ============================================================
    # 9. Future Roadmap
    # ============================================================
    add_styled_heading(doc, "9. Future Roadmap", level=1)

    roadmap = [
        ("Phase 1 (Current)", [
            "Resume writing with 3 templates",
            "Job search across 4 platforms",
            "Job matching with 5-dimension scoring",
            "Auto-apply via peekaboo",
            "Lark mobile access",
            "Application tracking",
        ]),
        ("Phase 2 (Planned)", [
            "Interview preparation coach skill",
            "Cover letter auto-generation per job",
            "LinkedIn profile optimization",
            "More job boards: Glassdoor, AngelList, WLAI",
            "Multi-language resume support (EN/CN/MS)",
        ]),
        ("Phase 3 (Future)", [
            "Application follow-up automation",
            "Salary negotiation assistant",
            "Career path recommendation engine",
            "Company research and culture matching",
            "Integration with more chat platforms (WhatsApp, Telegram)",
        ]),
    ]

    for phase_name, items in roadmap:
        p = doc.add_paragraph()
        run = p.add_run(phase_name)
        run.bold = True
        run.font.size = Pt(12)
        run.font.color.rgb = RGBColor(0x1A, 0x56, 0xDB)
        for item in items:
            doc.add_paragraph(item, style='List Bullet')
        doc.add_paragraph("")

    # --- Footer note ---
    doc.add_paragraph("")
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run("— End of Document —")
    run.font.size = Pt(10)
    run.font.color.rgb = RGBColor(0x99, 0x99, 0x99)
    run.italic = True

    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run("Generated by ResumeClaw Project | Built on OpenClaw")
    run.font.size = Pt(9)
    run.font.color.rgb = RGBColor(0xAA, 0xAA, 0xAA)

    # --- Save ---
    filename = f"ResumeClaw_Project_Documentation_{datetime.now().strftime('%Y%m%d')}.docx"
    filepath = os.path.join(OUTPUT_DIR, filename)
    doc.save(filepath)
    print(f"Document saved: {filepath}")
    return filepath


if __name__ == "__main__":
    path = build_doc()
    # Open in WPS Office if available
    import subprocess
    wps_path = "/Applications/wpsoffice.app"
    if os.path.exists(wps_path):
        subprocess.run(["open", "-a", wps_path, path])
        print("Opened in WPS Office")
    else:
        subprocess.run(["open", path])
        print("Opened with default app")
